"""
Unit tests for agent modules
"""

import pytest
from agents.researcher import ResearcherAgent
from agents.coder import CoderAgent
from agents.tester import TesterAgent
from agents.deployer import DeployerAgent

pytestmark = pytest.mark.asyncio


class TestResearcherAgent:
    """Tests for ResearcherAgent"""

    def test_analyze_app_type_finance(self):
        """Test app type detection for finance apps"""
        agent = ResearcherAgent()
        assert agent._analyze_app_type("personal finance tracker with budgets") == "finance"

    def test_analyze_app_type_health(self):
        """Test app type detection for health apps"""
        agent = ResearcherAgent()
        assert agent._analyze_app_type("health and wellness tracker with mood logging") == "health"

    def test_analyze_app_type_habit(self):
        """Test app type detection for habit apps"""
        agent = ResearcherAgent()
        assert agent._analyze_app_type("daily habit tracker with streaks") == "habit"

    def test_analyze_app_type_productivity(self):
        """Test app type detection for productivity apps"""
        agent = ResearcherAgent()
        assert agent._analyze_app_type("task planner with calendar sync") == "productivity"

    def test_analyze_app_type_education(self):
        """Test app type detection for education apps"""
        agent = ResearcherAgent()
        assert agent._analyze_app_type("flashcard study app with quizzes") == "education"

    def test_analyze_app_type_lifestyle(self):
        """Test app type detection for lifestyle apps"""
        agent = ResearcherAgent()
        assert agent._analyze_app_type("recipe manager with meal planning") == "lifestyle"

    def test_analyze_app_type_default(self):
        """Test app type detection default case"""
        agent = ResearcherAgent()
        assert agent._analyze_app_type("random app") == "general"

    def test_get_features_for_type(self):
        """Test feature extraction for app types"""
        agent = ResearcherAgent()
        finance_features = agent._get_features_for_type("finance")
        assert "expense_tracking" in finance_features
        assert "categorization" in finance_features

        habit_features = agent._get_features_for_type("habit")
        assert "habit_tracking" in habit_features
        assert "streaks" in habit_features

    def test_suggest_components(self):
        """Test component suggestion"""
        agent = ResearcherAgent()
        components = agent._suggest_components("finance", {})
        assert "Dashboard" in components
        assert "Navigation" in components


class TestCoderAgent:
    """Tests for CoderAgent"""

    def test_generate_app_name_finance(self):
        """Test app name generation for finance apps"""
        agent = CoderAgent()
        name = agent._generate_app_name("personal finance tracker with budgets", "finance")
        assert "Budget" in name or "Finance" in name

    def test_generate_app_name_habit(self):
        """Test app name generation for habit apps"""
        agent = CoderAgent()
        name = agent._generate_app_name("daily habit tracker", "habit")
        assert "Habit" in name or "Daily" in name

    def test_generate_description(self):
        """Test description generation"""
        agent = CoderAgent()
        desc = agent._generate_description("test prompt")
        assert "test prompt" in desc

    def test_generate_description_truncation(self):
        """Test description truncation for long prompts"""
        agent = CoderAgent()
        long_prompt = "a" * 300
        desc = agent._generate_description(long_prompt)
        assert len(desc) <= 203  # 200 + "..."
        assert desc.endswith("...")

    def test_finance_app_template(self):
        """Test finance app template generates valid code"""
        agent = CoderAgent()
        code = agent._finance_app_template("test prompt", {}, [])
        assert "useState" in code
        assert "Transaction" in code
        assert "categories" in code

    def test_habit_app_template(self):
        """Test habit app template generates valid code"""
        agent = CoderAgent()
        code = agent._habit_app_template("test prompt", {}, [])
        assert "useState" in code
        assert "streak" in code.lower()

    def test_productivity_app_template(self):
        """Test productivity app template generates valid code"""
        agent = CoderAgent()
        code = agent._productivity_app_template("test prompt", {}, [])
        assert "useState" in code
        assert "Task" in code


class TestTesterAgent:
    """Tests for TesterAgent"""

    def test_check_syntax_balanced_braces(self):
        """Test syntax check with balanced braces"""
        agent = TesterAgent()
        code = "function test() { if (true) { return 1; } }"
        issues = agent._check_syntax(code)
        assert len(issues) == 0

    def test_check_syntax_unbalanced_braces(self):
        """Test syntax check with unbalanced braces"""
        agent = TesterAgent()
        code = "function test() { if (true) { return 1; }"
        issues = agent._check_syntax(code)
        assert len(issues) == 1
        assert issues[0]["severity"] == "error"

    def test_check_syntax_empty_code(self):
        """Test syntax check with empty code"""
        agent = TesterAgent()
        issues = agent._check_syntax("")
        assert len(issues) == 1
        assert issues[0]["message"] == "Code is empty"

    def test_check_react_patterns_use_client(self):
        """Test React pattern check for use client directive"""
        agent = TesterAgent()
        code = '"use client";\nimport { useState } from "react";'
        issues = agent._check_react_patterns(code)
        # Should not have warning about use client
        use_client_warnings = [i for i in issues if "use client" in i.get("message", "")]
        assert len(use_client_warnings) == 0

    def test_check_react_patterns_missing_export(self):
        """Test React pattern check for missing default export"""
        agent = TesterAgent()
        code = '"use client";\nfunction MyComponent() { return <div />; }'
        issues = agent._check_react_patterns(code)
        export_warnings = [i for i in issues if "export" in i.get("message", "").lower()]
        assert len(export_warnings) > 0


class TestDeployerAgent:
    """Tests for DeployerAgent"""

    def test_generate_vercel_config(self):
        """Test Vercel config generation"""
        agent = DeployerAgent()
        config = agent._generate_vercel_config()
        assert config["framework"] == "nextjs"
        assert "buildCommand" in config
        assert "outputDirectory" in config

    def test_generate_build_config(self):
        """Test build config generation"""
        agent = DeployerAgent()
        config = agent._generate_build_config()
        assert "scripts" in config
        assert "dependencies" in config
        assert config["scripts"]["dev"] == "next dev"

    def test_generate_pwa_manifest(self):
        """Test PWA manifest generation"""
        agent = DeployerAgent()
        manifest = agent._generate_pwa_manifest()
        assert manifest["name"] == "Life Forge App"
        assert manifest["display"] == "standalone"
        assert "icons" in manifest

    def test_get_required_env_vars(self):
        """Test required env vars list"""
        agent = DeployerAgent()
        env_vars = agent._get_required_env_vars()
        assert len(env_vars) > 0
        assert any(e["name"] == "NEXT_PUBLIC_APP_URL" for e in env_vars)
