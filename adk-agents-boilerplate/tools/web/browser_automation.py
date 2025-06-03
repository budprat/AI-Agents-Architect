from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from typing import Dict, Any, Optional, List
import base64
import asyncio
from ..base_tool import BaseTool, ToolResponse
from ..tool_registry import ToolRegistry
import logging

logger = logging.getLogger(__name__)


class BrowserAutomationTool(BaseTool):
    """Browser automation tool inspired by Google's computer use capabilities."""
    
    def __init__(self):
        super().__init__(
            name="browser_automation",
            description="Automate browser interactions for dynamic content",
            parameters={
                "url": {"type": "string", "description": "URL to navigate to"},
                "actions": {"type": "array", "description": "List of actions to perform"},
                "screenshot": {"type": "boolean", "description": "Take screenshot", "default": False},
                "wait_for": {"type": "string", "description": "CSS selector to wait for"},
                "headless": {"type": "boolean", "description": "Run in headless mode", "default": True}
            }
        )
        self.capabilities = ["browser_automation", "screenshot", "dynamic_content", "form_interaction"]
        self.driver = None
    
    def validate_parameters(self, **kwargs) -> bool:
        """Validate input parameters."""
        if "url" not in kwargs:
            return False
        
        url = kwargs["url"]
        if not url.startswith(("http://", "https://")):
            return False
        
        return True
    
    async def execute(self, **kwargs) -> ToolResponse:
        """Execute browser automation."""
        url = kwargs["url"]
        actions = kwargs.get("actions", [])
        take_screenshot = kwargs.get("screenshot", False)
        wait_for = kwargs.get("wait_for", None)
        headless = kwargs.get("headless", True)
        
        # Run in executor to avoid blocking
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, self._execute_sync, 
                                         url, actions, take_screenshot, wait_for, headless)
    
    def _execute_sync(self, url: str, actions: List[Dict], take_screenshot: bool, 
                      wait_for: Optional[str], headless: bool) -> ToolResponse:
        """Synchronous execution of browser automation."""
        try:
            # Setup Chrome options
            chrome_options = Options()
            if headless:
                chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            
            # Initialize driver
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.get(url)
            
            # Wait for element if specified
            if wait_for:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, wait_for))
                )
            
            # Execute actions
            action_results = []
            for action in actions:
                result = self._execute_action(action)
                action_results.append(result)
            
            # Get page data
            data = {
                "url": self.driver.current_url,
                "title": self.driver.title,
                "action_results": action_results
            }
            
            artifacts = []
            
            # Take screenshot if requested
            if take_screenshot:
                screenshot_data = self.driver.get_screenshot_as_base64()
                artifacts.append({
                    "type": "screenshot",
                    "name": "screenshot.png",
                    "content": screenshot_data,
                    "encoding": "base64"
                })
                data["screenshot"] = True
            
            # Get page source
            page_source = self.driver.page_source
            if len(page_source) > 10000:
                artifacts.append({
                    "type": "html",
                    "name": "page_source.html",
                    "content": page_source,
                    "size": len(page_source)
                })
            
            return ToolResponse(
                success=True,
                data=data,
                metadata={
                    "num_actions": len(actions),
                    "page_size": len(page_source)
                },
                artifacts=artifacts
            )
            
        except Exception as e:
            logger.error(f"Browser automation failed: {str(e)}")
            return ToolResponse(
                success=False,
                data=None,
                error=str(e)
            )
        finally:
            if self.driver:
                self.driver.quit()
    
    def _execute_action(self, action: Dict) -> Dict[str, Any]:
        """Execute a single browser action."""
        action_type = action.get("type")
        
        try:
            if action_type == "click":
                selector = action.get("selector")
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                element.click()
                return {"type": "click", "success": True, "selector": selector}
            
            elif action_type == "input":
                selector = action.get("selector")
                text = action.get("text", "")
                element = self.driver.find_element(By.CSS_SELECTOR, selector)
                element.clear()
                element.send_keys(text)
                return {"type": "input", "success": True, "selector": selector}
            
            elif action_type == "wait":
                seconds = action.get("seconds", 1)
                asyncio.sleep(seconds)
                return {"type": "wait", "success": True, "seconds": seconds}
            
            elif action_type == "scroll":
                pixels = action.get("pixels", 0)
                self.driver.execute_script(f"window.scrollBy(0, {pixels})")
                return {"type": "scroll", "success": True, "pixels": pixels}
            
            elif action_type == "extract":
                selector = action.get("selector")
                elements = self.driver.find_elements(By.CSS_SELECTOR, selector)
                texts = [elem.text for elem in elements]
                return {"type": "extract", "success": True, "selector": selector, "texts": texts}
            
            else:
                return {"type": action_type, "success": False, "error": "Unknown action type"}
                
        except Exception as e:
            return {"type": action_type, "success": False, "error": str(e)}


# Register the tool
ToolRegistry.register("browser_automation", BrowserAutomationTool)