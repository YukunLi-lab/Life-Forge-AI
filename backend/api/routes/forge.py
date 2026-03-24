"""
Forge API routes - handles app generation requests
Production-ready with proper error handling and agent orchestration
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from pydantic import BaseModel, Field
from typing import Optional
import uuid
import logging

from db.database import get_db
from models.models import ForgedApp
from agents.researcher import ResearcherAgent
from agents.coder import CoderAgent
from agents.tester import TesterAgent
from agents.deployer import DeployerAgent

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/forge", tags=["Forge"])


# =============================================================================
// Request/Response Models
# =============================================================================

class ForgeRequest(BaseModel):
    """Request model for forging a new app with validation"""
    prompt: str = Field(
        ...,
        min_length=10,
        max_length=2000,
        description="Natural language description of the app"
    )
    category: Optional[str] = Field(
        None,
        description="App category (finance, health, productivity, etc.)"
    )
    user_id: Optional[str] = Field(
        None,
        description="User ID if authenticated"
    )

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "prompt": "A personal finance tracker with expense categorization, charts, and saving goals",
                    "category": "finance"
                }
            ]
        }
    }


class ForgeResponse(BaseModel):
    """Response model for forged app"""
    id: str
    name: str
    description: str
    code: str
    status: str
    category: Optional[str] = None


class AgentStatusResponse(BaseModel):
    """Agent status response"""
    agent: str
    status: str
    progress: int
    message: str


# =============================================================================
// Agent Initialization (Singleton pattern for connection reuse)
// =============================================================================

researcher = ResearcherAgent()
coder = CoderAgent()
tester = TesterAgent()
deployer = DeployerAgent()


# =============================================================================
// Forge Endpoint
# =============================================================================

@router.post("", response_model=ForgeResponse)
async def forge_app(
    request: ForgeRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Forge a new app from natural language prompt.

    Orchestrates the multi-agent swarm:
    1. Researcher - Analyzes prompt and gathers best practices
    2. Coder - Generates the React application code
    3. Tester - Validates the generated code
    4. Deployer - Prepares deployment configuration
    """
    app_id = str(uuid.uuid4())
    logger.info(f"Starting forge process for app {app_id}", extra={"app_id": app_id})

    try:
        # Create app record
        app = ForgedApp(
            id=app_id,
            name="Forging...",
            description="",
            prompt=request.prompt,
            code="",
            status="forging",
            category=request.category,
            author_id=request.user_id or "anonymous"
        )

        db.add(app)
        await db.commit()

        # Build agent context with app_id for traceability
        agent_context = {"app_id": app_id}

        # Step 1: Research
        logger.info("Running Researcher agent...")
        research_result = await researcher.run(
            input_data=request.prompt,
            context=agent_context,
            db=db
        )
        logger.info(
            "Research complete",
            extra={"message": research_result.get("message")}
        )

        # Step 2: Code Generation
        logger.info("Running Coder agent...")
        code_result = await coder.run(
            input_data=request.prompt,
            context={**agent_context, "research": research_result},
            db=db
        )
        logger.info(
            "Code generation complete",
            extra={"app_name": code_result.get("name"), "code_length": len(code_result.get("code", ""))}
        )

        # Step 3: Testing
        logger.info("Running Tester agent...")
        test_result = await tester.run(
            input_data=code_result.get("code", ""),
            context={**agent_context, "name": code_result.get("name")},
            db=db
        )
        logger.info(
            "Testing complete",
            extra={"score": test_result.get("score"), "issues": len(test_result.get("issues", []))}
        )

        # Step 4: Deployment preparation
        logger.info("Running Deployer agent...")
        deploy_result = await deployer.run(
            input_data={"app_id": app_id, "code": code_result.get("code", "")},
            context={},
            db=db
        )
        logger.info("Deployment preparation complete")

        # Update app with results
        app.name = code_result.get("name", "Untitled App")
        app.description = code_result.get("description", "")
        app.code = code_result.get("code", "")
        app.status = "ready"

        await db.commit()

        logger.info(f"App {app_id} forged successfully", extra={"name": app.name})

        return ForgeResponse(
            id=app_id,
            name=app.name,
            description=app.description,
            code=app.code,
            status=app.status,
            category=app.category
        )

    except Exception as e:
        logger.error(
            f"Error forging app: {e}",
            extra={"app_id": app_id, "error": str(e)},
            exc_info=True
        )
        raise HTTPException(
            status_code=500,
            detail={
                "error": "Failed to forge app",
                "message": str(e) if logger.isEnabledFor(logging.DEBUG) else "Internal server error"
            }
        )


@router.get("/{app_id}/status")
async def get_forge_status(
    app_id: str,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Get the forging status of an app"""
    from sqlalchemy import select

    result = await db.execute(select(ForgedApp).where(ForgedApp.id == app_id))
    app = result.scalar_one_or_none()

    if not app:
        raise HTTPException(status_code=404, detail="App not found")

    return {
        "id": app.id,
        "status": app.status,
        "name": app.name,
        "progress": 100 if app.status == "ready" else 50
    }


@router.get("/{app_id}")
async def get_app(
    app_id: str,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Get an app by ID"""
    from sqlalchemy import select

    result = await db.execute(select(ForgedApp).where(ForgedApp.id == app_id))
    app = result.scalar_one_or_none()

    if not app:
        raise HTTPException(status_code=404, detail="App not found")

    return {
        "id": app.id,
        "name": app.name,
        "description": app.description,
        "prompt": app.prompt,
        "code": app.code,
        "status": app.status,
        "category": app.category,
        "author_id": app.author_id,
        "created_at": app.created_at.isoformat() if app.created_at else None,
        "updated_at": app.updated_at.isoformat() if app.updated_at else None
    }


@router.put("/{app_id}")
async def update_app(
    app_id: str,
    code: str,
    db: AsyncSession = Depends(get_db)
) -> dict:
    """Update app code"""
    from sqlalchemy import select
    from datetime import datetime

    result = await db.execute(select(ForgedApp).where(ForgedApp.id == app_id))
    app = result.scalar_one_or_none()

    if not app:
        raise HTTPException(status_code=404, detail="App not found")

    app.code = code
    app.updated_at = datetime.utcnow()

    await db.commit()

    return {"success": True, "id": app_id}
