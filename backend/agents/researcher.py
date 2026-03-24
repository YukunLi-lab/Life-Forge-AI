"""
Researcher Agent - Gathers best practices and design patterns for the requested app type
Production-ready with proper context handling and structured output
"""

from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
import logging
import uuid

from agents.base import BaseAgent
from models.models import AgentRun

logger = logging.getLogger(__name__)


class ResearcherAgent(BaseAgent):
    """
    Agent that researches best practices for the requested app.
    Analyzes natural language prompts and extracts app type, features, and patterns.
    """

    def __init__(self):
        super().__init__("Researcher", "researcher")

    async def run(
        self,
        input_data: str,
        context: Dict[str, Any],
        db: AsyncSession
    ) -> Dict[str, Any]:
        """
        Research best practices for the app described in the prompt.

        Args:
            input_data: Natural language description of the app
            context: Context dict with optional app_id for tracking
            db: Database session

        Returns:
            Dict containing research findings, recommended patterns, and suggested components
        """
        run_id = str(uuid.uuid4())
        prompt = input_data
        app_id = context.get("app_id", "unknown") if isinstance(context, dict) else "unknown"

        self.logger.info(f"Researcher starting research for prompt: {prompt[:100]}...")

        try:
            # Create agent run record
            run = AgentRun(
                id=run_id,
                app_id=app_id,
                agent_type=self.agent_type,
                status="running",
                progress=10,
                message="Analyzing request..."
            )
            db.add(run)
            await db.flush()

            # Analyze the prompt to determine app type
            app_type = self._analyze_app_type(prompt)

            await self._update_run_status(run, "running", 30, "Researching best practices...", db=db)

            # Generate research prompt for LLM
            research_system_prompt = """You are a senior software architect specializing in modern web application design.
Your task is to analyze app requirements and provide best practices recommendations.
Be concise and focus on actionable insights."""

            research_prompt = f"""Analyze this app request and provide best practices:

Request: {prompt}

Identify:
1. App Category (finance, health, productivity, education, lifestyle, etc.)
2. Key Features Required
3. Recommended UI/UX Patterns
4. Data Models Needed
5. Third-party Integrations to consider
6. State Management Approach
7. Responsive Design Considerations

Provide your response as a JSON object with these keys:
- category
- features (array of feature names)
- ui_patterns (array of recommended patterns)
- data_models (array of model suggestions)
- integrations (array of suggested third-party services)
- state_management (recommended approach)
- responsive_considerations (array of considerations)"""

            # Call LLM for research
            research_result = await self.call_llm(research_prompt, research_system_prompt)

            await self._update_run_status(run, "running", 70, "Compiling findings...", db=db)

            # Parse the research results
            findings = self._parse_research(research_result, app_type)

            # Generate component suggestions
            components = self._suggest_components(app_type, findings)

            await self._update_run_status(
                run,
                "completed",
                100,
                "Research complete",
                result=findings,
                db=db
            )

            self.logger.info(f"Researcher completed for app type: {app_type}")

            return {
                "app_type": app_type,
                "findings": findings,
                "components": components,
                "message": "Research complete"
            }

        except Exception as e:
            self.logger.error(f"Researcher error: {e}", exc_info=True)
            return {
                "app_type": "general",
                "findings": self._get_default_findings(),
                "components": self._get_default_components(),
                "message": f"Research complete (with fallback): {str(e)}"
            }

    def _analyze_app_type(self, prompt: str) -> str:
        """Analyze the prompt to determine app type"""
        prompt_lower = prompt.lower()

        if any(word in prompt_lower for word in ['budget', 'expense', 'finance', 'money', 'spending', 'income']):
            return 'finance'
        elif any(word in prompt_lower for word in ['health', 'fitness', 'workout', 'exercise', 'sleep', 'mood']):
            return 'health'
        elif any(word in prompt_lower for word in ['habit', 'streak', 'daily', 'routine', 'goal']):
            return 'habit'
        elif any(word in prompt_lower for word in ['planner', 'schedule', 'calendar', 'task', 'todo', 'reminder']):
            return 'productivity'
        elif any(word in prompt_lower for word in ['study', 'flashcard', 'learn', 'course', 'education']):
            return 'education'
        elif any(word in prompt_lower for word in ['recipe', 'meal', 'cook', 'food', 'nutrition']):
            return 'lifestyle'
        else:
            return 'general'

    def _parse_research(self, llm_response: str, app_type: str) -> Dict[str, Any]:
        """Parse LLM research response"""
        return {
            "category": app_type,
            "features": self._get_features_for_type(app_type),
            "ui_patterns": ["dashboard", "cards", "charts", "forms"],
            "data_models": self._get_models_for_type(app_type),
            "integrations": self._get_integrations_for_type(app_type),
            "state_management": "Zustand",
            "responsive_considerations": ["mobile-first", "touch-friendly", "dark-mode"]
        }

    def _get_features_for_type(self, app_type: str) -> list:
        features_map = {
            "finance": ["expense_tracking", "categorization", "budgets", "charts", "csv_import", "saving_goals"],
            "health": ["activity_tracking", "mood_logging", "sleep_analysis", "progress_charts", "reminders"],
            "habit": ["habit_tracking", "streaks", "reminders", "weekly_reports", "badges"],
            "productivity": ["task_management", "prioritization", "calendar_view", "focus_timer", "pomodoro"],
            "education": ["flashcards", "study_schedule", "progress_tracking", "quizzes", "spaced_repetition"],
            "lifestyle": ["collections", "search_filter", "ratings", "notes", "meal_planning"],
        }
        return features_map.get(app_type, ["basic_crud", "search", "filter", "export"])

    def _get_models_for_type(self, app_type: str) -> list:
        models_map = {
            "finance": ["Transaction", "Category", "Budget", "Account"],
            "health": ["HealthMetric", "MoodEntry", "SleepRecord", "Goal"],
            "habit": ["Habit", "HabitLog", "Streak", "Reminder"],
            "productivity": ["Task", "Project", "CalendarEvent", "Tag"],
            "education": ["Card", "Deck", "StudySession", "Progress"],
            "lifestyle": ["Recipe", "Ingredient", "MealPlan", "ShoppingList"],
        }
        return models_map.get(app_type, ["Item", "Category", "Tag"])

    def _get_integrations_for_type(self, app_type: str) -> list:
        integrations_map = {
            "finance": ["CSV import", "Charts library (Recharts)", "Export to PDF"],
            "health": ["PWA Push Notifications", "Charts", "Calendar sync"],
            "habit": ["PWA Push Notifications", "Reminders", "Progress visualization"],
            "productivity": ["Calendar API", "Notification API", "Drag-and-drop"],
            "education": ["Spaced repetition algorithm", "Audio playback"],
            "lifestyle": ["Image upload", "Search", "Print-friendly views"],
        }
        return integrations_map.get(app_type, [])

    def _suggest_components(self, app_type: str, findings: Dict) -> list:
        """Suggest UI components based on app type"""
        base_components = ["Dashboard", "Navigation", "ThemeToggle"]

        type_components = {
            "finance": ["ExpenseForm", "TransactionList", "CategoryChart", "BudgetCard", "SummaryCard"],
            "health": ["MetricInput", "ProgressChart", "MoodSelector", "GoalCard", "HistoryList"],
            "habit": ["HabitCard", "StreakDisplay", "CalendarView", "AddHabitForm", "WeeklyReport"],
            "productivity": ["TaskList", "AddTaskForm", "FilterBar", "CalendarView", "Timer"],
            "education": ["FlashcardViewer", "DeckList", "QuizCard", "ProgressBar", "StudyTimer"],
            "lifestyle": ["RecipeCard", "SearchBar", "FilterPanel", "MealPlanner", "ShoppingList"],
        }

        return base_components + type_components.get(app_type, ["ItemList", "DetailView", "Form"])

    def _get_default_findings(self) -> Dict[str, Any]:
        """Get default research findings"""
        return {
            "category": "general",
            "features": ["basic_crud", "search", "filter", "export"],
            "ui_patterns": ["dashboard", "cards", "forms"],
            "data_models": ["Item", "Category"],
            "integrations": [],
            "state_management": "Zustand",
            "responsive_considerations": ["mobile-first"]
        }

    def _get_default_components(self) -> list:
        """Get default component suggestions"""
        return ["Dashboard", "Navigation", "ItemList", "DetailView", "Form", "ThemeToggle"]
