import asyncio
import httpx
import logging
from typing import Dict, Any, Optional, List
from datetime import datetime
from .a2a_protocol_server import TaskPushNotificationConfig, A2ATask

logger = logging.getLogger(__name__)


class WebhookNotificationHandler:
    """
    Handles sending webhook notifications for A2A protocol compliance.
    Implements push notification functionality as per A2A specification.
    """
    
    def __init__(self, timeout: float = 30.0):
        self.timeout = timeout
        self.client = httpx.AsyncClient(timeout=timeout)
        self.retry_queue = asyncio.Queue()
        self._running = False
        self._retry_task = None
    
    async def start(self):
        """Start the webhook handler and retry processor."""
        self._running = True
        self._retry_task = asyncio.create_task(self._process_retry_queue())
        logger.info("Webhook notification handler started")
    
    async def stop(self):
        """Stop the webhook handler."""
        self._running = False
        if self._retry_task:
            self._retry_task.cancel()
            try:
                await self._retry_task
            except asyncio.CancelledError:
                pass
        await self.client.aclose()
        logger.info("Webhook notification handler stopped")
    
    async def send_task_notification(
        self,
        task: A2ATask,
        config: TaskPushNotificationConfig,
        event_type: str
    ):
        """
        Send a webhook notification for a task event.
        
        Args:
            task: The task that triggered the notification
            config: Push notification configuration
            event_type: Type of event (task.completed, task.failed, task.progress)
        """
        if not config.enabled or event_type not in config.events:
            return
        
        # Prepare notification payload
        payload = {
            "event": event_type,
            "timestamp": datetime.utcnow().isoformat(),
            "task": task.model_dump(),
            "agent": {
                "name": "agent_name",  # Would be injected from server context
                "id": "agent_id"
            }
        }
        
        # Prepare headers
        headers = {
            "Content-Type": "application/json",
            "User-Agent": "A2A-Agent-Webhook/1.0"
        }
        
        # Add authentication if configured
        if config.auth_token:
            if config.auth_type == "bearer":
                headers["Authorization"] = f"Bearer {config.auth_token}"
            elif config.auth_type == "basic":
                headers["Authorization"] = f"Basic {config.auth_token}"
            elif config.auth_type == "custom":
                headers["X-Auth-Token"] = config.auth_token
        
        # Send notification with retry logic
        await self._send_with_retry(
            url=config.webhook_url,
            payload=payload,
            headers=headers,
            retry_config=config.retry_config,
            task_id=task.id,
            event_type=event_type
        )
    
    async def _send_with_retry(
        self,
        url: str,
        payload: Dict[str, Any],
        headers: Dict[str, str],
        retry_config: Dict[str, Any],
        task_id: str,
        event_type: str,
        attempt: int = 1
    ):
        """Send webhook with retry logic."""
        try:
            logger.info(f"Sending webhook notification for task {task_id}, event {event_type}, attempt {attempt}")
            
            response = await self.client.post(
                url,
                json=payload,
                headers=headers
            )
            
            # Check if successful (2xx status codes)
            if 200 <= response.status_code < 300:
                logger.info(f"Webhook notification sent successfully for task {task_id}")
                return
            
            # Log non-success response
            logger.warning(f"Webhook returned status {response.status_code} for task {task_id}")
            
            # Retry if not successful and retries remaining
            max_retries = retry_config.get("max_retries", 3)
            if attempt < max_retries:
                await self._schedule_retry(
                    url, payload, headers, retry_config, task_id, event_type, attempt
                )
            else:
                logger.error(f"Webhook notification failed after {max_retries} attempts for task {task_id}")
                
        except Exception as e:
            logger.error(f"Webhook notification error for task {task_id}: {str(e)}")
            
            # Retry on exception if retries remaining
            max_retries = retry_config.get("max_retries", 3)
            if attempt < max_retries:
                await self._schedule_retry(
                    url, payload, headers, retry_config, task_id, event_type, attempt
                )
            else:
                logger.error(f"Webhook notification failed permanently for task {task_id}")
    
    async def _schedule_retry(
        self,
        url: str,
        payload: Dict[str, Any],
        headers: Dict[str, str],
        retry_config: Dict[str, Any],
        task_id: str,
        event_type: str,
        attempt: int
    ):
        """Schedule a retry attempt."""
        retry_delay = retry_config.get("retry_delay", 1000)  # milliseconds
        backoff_multiplier = retry_config.get("backoff_multiplier", 2.0)
        
        # Calculate delay with exponential backoff
        delay_ms = retry_delay * (backoff_multiplier ** (attempt - 1))
        delay_seconds = delay_ms / 1000.0
        
        logger.info(f"Scheduling retry for task {task_id} in {delay_seconds} seconds")
        
        # Add to retry queue
        retry_item = {
            "url": url,
            "payload": payload,
            "headers": headers,
            "retry_config": retry_config,
            "task_id": task_id,
            "event_type": event_type,
            "attempt": attempt + 1,
            "retry_at": datetime.utcnow().timestamp() + delay_seconds
        }
        
        await self.retry_queue.put(retry_item)
    
    async def _process_retry_queue(self):
        """Process the retry queue in the background."""
        while self._running:
            try:
                # Wait for retry items with timeout
                retry_item = await asyncio.wait_for(
                    self.retry_queue.get(),
                    timeout=1.0
                )
                
                # Check if it's time to retry
                current_time = datetime.utcnow().timestamp()
                if current_time >= retry_item["retry_at"]:
                    # Time to retry
                    await self._send_with_retry(
                        url=retry_item["url"],
                        payload=retry_item["payload"],
                        headers=retry_item["headers"],
                        retry_config=retry_item["retry_config"],
                        task_id=retry_item["task_id"],
                        event_type=retry_item["event_type"],
                        attempt=retry_item["attempt"]
                    )
                else:
                    # Not yet time, put it back in queue
                    await self.retry_queue.put(retry_item)
                    await asyncio.sleep(0.1)  # Small delay to prevent tight loop
                
            except asyncio.TimeoutError:
                # No items in queue, continue
                continue
            except Exception as e:
                logger.error(f"Error processing retry queue: {str(e)}")
                await asyncio.sleep(1.0)  # Wait before continuing
    
    async def test_webhook(self, webhook_url: str, auth_token: Optional[str] = None) -> bool:
        """
        Test a webhook URL to verify it's reachable.
        
        Args:
            webhook_url: The webhook URL to test
            auth_token: Optional authentication token
            
        Returns:
            True if webhook is reachable, False otherwise
        """
        try:
            headers = {"Content-Type": "application/json"}
            if auth_token:
                headers["Authorization"] = f"Bearer {auth_token}"
            
            test_payload = {
                "event": "webhook.test",
                "timestamp": datetime.utcnow().isoformat(),
                "message": "This is a test webhook notification"
            }
            
            response = await self.client.post(
                webhook_url,
                json=test_payload,
                headers=headers
            )
            
            return 200 <= response.status_code < 300
            
        except Exception as e:
            logger.error(f"Webhook test failed: {str(e)}")
            return False


# Global webhook handler instance
webhook_handler = WebhookNotificationHandler()