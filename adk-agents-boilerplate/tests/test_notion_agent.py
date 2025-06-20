#!/usr/bin/env python3
"""
Tests for Notion Agent
"""

import pytest
from unittest.mock import Mock, patch
from datetime import datetime

from agents.notion.agent import NotionAgent


class TestNotionAgent:
    """Test suite for NotionAgent"""
    
    @pytest.fixture
    def notion_agent(self):
        """Create a notion agent instance for testing"""
        return NotionAgent()
    
    def test_initialization(self, notion_agent):
        """Test agent initialization"""
        assert notion_agent.name == "notion"
        assert notion_agent.model is not None
        assert len(notion_agent.tools) == 10
        assert notion_agent.get_default_instruction() is not None
    
    def test_create_page(self, notion_agent):
        """Test create_page tool"""
        result = notion_agent.create_page(
            title="Test Page",
            content="This is a test page content",
            parent_id="workspace"
        )
        
        assert isinstance(result, dict)
        assert "page_id" in result
        assert "title" in result
        assert "status" in result
        assert "url" in result
        assert result["title"] == "Test Page"
        assert result["status"] == "created"
    
    def test_get_page(self, notion_agent):
        """Test get_page tool"""
        # First create a page
        create_result = notion_agent.create_page(
            title="Page to Retrieve",
            content="Content to retrieve"
        )
        page_id = create_result["page_id"]
        
        # Then retrieve it
        result = notion_agent.get_page(page_id)
        
        assert isinstance(result, dict)
        assert "page_id" in result
        assert "title" in result
        assert "content" in result
        assert "properties" in result
        assert result["page_id"] == page_id
        assert result["title"] == "Page to Retrieve"
    
    def test_update_page(self, notion_agent):
        """Test update_page tool"""
        # First create a page
        create_result = notion_agent.create_page(
            title="Original Title",
            content="Original content"
        )
        page_id = create_result["page_id"]
        
        # Update the page
        result = notion_agent.update_page(
            page_id=page_id,
            title="Updated Title",
            content="Updated content with new information"
        )
        
        assert isinstance(result, dict)
        assert "page_id" in result
        assert "status" in result
        assert "updated_fields" in result
        assert result["page_id"] == page_id
        assert result["status"] == "updated"
        assert "title" in result["updated_fields"]
    
    def test_delete_page(self, notion_agent):
        """Test delete_page tool"""
        # First create a page
        create_result = notion_agent.create_page(
            title="Page to Delete",
            content="This will be deleted"
        )
        page_id = create_result["page_id"]
        
        # Delete the page
        result = notion_agent.delete_page(page_id)
        
        assert isinstance(result, dict)
        assert "page_id" in result
        assert "status" in result
        assert result["page_id"] == page_id
        assert result["status"] == "deleted"
    
    def test_search_pages(self, notion_agent):
        """Test search_pages tool"""
        result = notion_agent.search_pages(
            query="test",
            filters={"type": "page"}
        )
        
        assert isinstance(result, dict)
        assert "results" in result
        assert "total_count" in result
        assert "query" in result
        assert isinstance(result["results"], list)
        assert result["query"] == "test"
    
    def test_create_database(self, notion_agent):
        """Test create_database tool"""
        properties = {
            "Name": {"type": "title"},
            "Status": {"type": "select", "options": ["Todo", "In Progress", "Done"]},
            "Priority": {"type": "select", "options": ["High", "Medium", "Low"]},
            "Due Date": {"type": "date"}
        }
        
        result = notion_agent.create_database(
            title="Task Database",
            properties=properties,
            parent_id="workspace"
        )
        
        assert isinstance(result, dict)
        assert "database_id" in result
        assert "title" in result
        assert "status" in result
        assert result["title"] == "Task Database"
        assert result["status"] == "created"
    
    def test_query_database(self, notion_agent):
        """Test query_database tool"""
        # Assume we have a database ID
        database_id = "test_database_id"
        
        result = notion_agent.query_database(
            database_id=database_id,
            filters={"property": "Status", "select": {"equals": "In Progress"}},
            sorts=[{"property": "Priority", "direction": "ascending"}]
        )
        
        assert isinstance(result, dict)
        assert "results" in result
        assert "total_count" in result
        assert "has_more" in result
        assert isinstance(result["results"], list)
    
    def test_add_database_item(self, notion_agent):
        """Test add_database_item tool"""
        database_id = "test_database_id"
        
        properties = {
            "Name": "New Task Item",
            "Status": "Todo",
            "Priority": "High",
            "Due Date": "2024-12-31"
        }
        
        result = notion_agent.add_database_item(
            database_id=database_id,
            properties=properties
        )
        
        assert isinstance(result, dict)
        assert "item_id" in result
        assert "status" in result
        assert result["status"] == "created"
    
    def test_create_block(self, notion_agent):
        """Test create_block tool"""
        blocks = [
            {"type": "heading_1", "content": "Main Heading"},
            {"type": "paragraph", "content": "This is a paragraph block."},
            {"type": "bulleted_list_item", "content": "First bullet point"},
            {"type": "bulleted_list_item", "content": "Second bullet point"},
            {"type": "code", "content": "print('Hello, World!')", "language": "python"}
        ]
        
        result = notion_agent.create_block(
            parent_id="test_page_id",
            blocks=blocks
        )
        
        assert isinstance(result, dict)
        assert "block_ids" in result
        assert "status" in result
        assert len(result["block_ids"]) == len(blocks)
        assert result["status"] == "created"
    
    def test_get_workspace_info(self, notion_agent):
        """Test get_workspace_info tool"""
        result = notion_agent.get_workspace_info()
        
        assert isinstance(result, dict)
        assert "workspace_name" in result
        assert "workspace_id" in result
        assert "users_count" in result
        assert "pages_count" in result
        assert "databases_count" in result
    
    def test_search_with_advanced_filters(self, notion_agent):
        """Test search with complex filters"""
        result = notion_agent.search_pages(
            query="project",
            filters={
                "type": "page",
                "property": "Status",
                "value": "Active"
            }
        )
        
        assert isinstance(result, dict)
        assert "results" in result
        assert isinstance(result["results"], list)
    
    def test_create_page_with_blocks(self, notion_agent):
        """Test creating a page with initial block content"""
        blocks = [
            {"type": "heading_1", "content": "Welcome"},
            {"type": "paragraph", "content": "This page was created with initial blocks."}
        ]
        
        result = notion_agent.create_page(
            title="Page with Blocks",
            content="",  # Empty since we're using blocks
            parent_id="workspace",
            blocks=blocks
        )
        
        assert isinstance(result, dict)
        assert result["status"] == "created"
    
    def test_update_database_item(self, notion_agent):
        """Test updating a database item"""
        # First add an item
        add_result = notion_agent.add_database_item(
            database_id="test_db",
            properties={"Name": "Original Item", "Status": "Todo"}
        )
        item_id = add_result["item_id"]
        
        # Update it
        result = notion_agent.update_page(
            page_id=item_id,
            properties={"Status": "Done"}
        )
        
        assert isinstance(result, dict)
        assert result["status"] == "updated"
    
    def test_query_database_with_pagination(self, notion_agent):
        """Test database query with pagination"""
        result = notion_agent.query_database(
            database_id="test_db",
            page_size=10,
            start_cursor=None
        )
        
        assert isinstance(result, dict)
        assert "results" in result
        assert "has_more" in result
        if result["has_more"]:
            assert "next_cursor" in result
    
    def test_create_linked_database(self, notion_agent):
        """Test creating a linked database view"""
        result = notion_agent.create_database(
            title="Filtered View",
            properties={},  # Inherits from source
            parent_id="page_id",
            source_database_id="original_db_id"
        )
        
        assert isinstance(result, dict)
        assert result["status"] == "created"
    
    def test_error_handling_invalid_page_id(self, notion_agent):
        """Test error handling with invalid page ID"""
        result = notion_agent.get_page("invalid_page_id_12345")
        
        assert isinstance(result, dict)
        assert result.get("status") == "error" or "error" in result
    
    def test_complex_block_creation(self, notion_agent):
        """Test creating various block types"""
        blocks = [
            {"type": "heading_2", "content": "Section Title"},
            {"type": "numbered_list_item", "content": "First item"},
            {"type": "numbered_list_item", "content": "Second item"},
            {"type": "toggle", "content": "Expandable section", "children": [
                {"type": "paragraph", "content": "Hidden content"}
            ]},
            {"type": "quote", "content": "This is a quote block"},
            {"type": "divider"},
            {"type": "table_of_contents"}
        ]
        
        result = notion_agent.create_block(
            parent_id="test_page",
            blocks=blocks
        )
        
        assert isinstance(result, dict)
        assert result["status"] == "created"