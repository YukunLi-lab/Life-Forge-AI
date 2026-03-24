"""
Coder Agent - Generates full-stack Next.js application code
"""

from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
import logging
import uuid
import re

from agents.base import BaseAgent
from models.models import AgentRun

logger = logging.getLogger(__name__)


class CoderAgent(BaseAgent):
    """Agent that generates application code based on research findings"""

    def __init__(self):
        super().__init__("Coder", "coder")

    async def run(
        self,
        input_data: str,
        context: Dict[str, Any],
        db: AsyncSession
    ) -> Dict[str, Any]:
        """
        Generate application code based on the prompt and research findings.

        Args:
            input_data: Original user prompt
            context: Research findings from Researcher agent
            db: Database session

        Returns:
            Dict containing generated app name, description, and code
        """
        run_id = str(uuid.uuid4())
        prompt = input_data
        self.logger.info(f"Coder starting code generation for: {prompt[:100]}...")

        try:
            app_id = context.get('app_id', 'unknown') if isinstance(context, dict) else 'unknown'

            run = AgentRun(
                id=run_id,
                app_id=app_id,
                agent_type=self.agent_type,
                status="running",
                progress=10,
                message="Generating app structure..."
            )
            db.add(run)
            await db.commit()

            await self._update_run_status(run, "running", 20, "Creating app components...", db=db)

            # Extract research findings
            if isinstance(context, dict):
                research = context.get('findings', {})
                app_type = context.get('app_type', 'general')
                components = context.get('components', [])
            else:
                research = {}
                app_type = 'general'
                components = []

            # Generate app name from prompt
            app_name = self._generate_app_name(prompt, app_type)
            app_description = self._generate_description(prompt)

            await self._update_run_status(run, "running", 40, "Writing React components...", db=db)

            # Generate the main app code
            main_code = self._generate_main_app(prompt, app_type, research, components)

            await self._update_run_status(run, "running", 70, "Adding TypeScript types...", db=db)

            # Generate type definitions
            types_code = self._generate_types(app_type, research)

            await self._update_run_status(run, "running", 85, "Creating configuration...", db=db)

            # Generate package.json and config
            config = self._generate_config(app_name, app_type)

            await self._update_run_status(run, "completed", 100, "Code generation complete", result={
                "name": app_name,
                "description": app_description
            }, db=db)

            self.logger.info(f"Coder completed: {app_name}")

            return {
                "name": app_name,
                "description": app_description,
                "code": main_code,
                "types": types_code,
                "config": config,
                "app_type": app_type,
                "components": components,
                "message": "Code generation complete"
            }

        except Exception as e:
            self.logger.error(f"Coder error: {e}", exc_info=True)
            return self._get_fallback_response(prompt)

    def _generate_app_name(self, prompt: str, app_type: str) -> str:
        """Generate an app name from the prompt"""
        # Extract key words from prompt
        words = re.findall(r'\b[a-zA-Z]{3,}\b', prompt.lower())
        key_words = [w for w in words if w not in [
            'personal', 'tracker', 'with', 'that', 'have', 'should',
            'include', 'features', 'tracking', 'build', 'daily', 'app'
        ][:5]

        type_names = {
            'finance': ['Budget', 'Expense', 'Finance', 'Money'],
            'health': ['Health', 'Wellness', 'Vital', 'Fit'],
            'habit': ['Habit', 'Streak', 'Routine', 'Daily'],
            'productivity': ['Task', 'Plan', 'Focus', 'Flow'],
            'education': ['Study', 'Learn', 'Flash', 'Mind'],
            'lifestyle': ['Life', 'Daily', 'Personal', 'My'],
        }

        prefix = type_names.get(app_type, ['Life'])[0]
        suffix = key_words[0].capitalize() if key_words else 'App'

        return f"{prefix} {suffix}"

    def _generate_description(self, prompt: str) -> str:
        """Generate app description"""
        return prompt[:200] + "..." if len(prompt) > 200 else prompt

    def _generate_main_app(self, prompt: str, app_type: str, research: Dict, components: list) -> str:
        """Generate the main React component code"""

        type_templates = {
            'finance': self._finance_app_template,
            'health': self._health_app_template,
            'habit': self._habit_app_template,
            'productivity': self._productivity_app_template,
            'education': self._education_app_template,
            'lifestyle': self._lifestyle_app_template,
        }

        template_func = type_templates.get(app_type, self._generic_app_template)
        return template_func(prompt, research, components)

    def _finance_app_template(self, prompt: str, research: Dict, components: list) -> str:
        return '''"use client";

import { useState, useEffect } from 'react';

interface Transaction {
  id: string;
  amount: number;
  category: string;
  description: string;
  date: string;
}

const categories = ['Food', 'Transport', 'Entertainment', 'Shopping', 'Bills', 'Health', 'Other'];

export default function FinanceTracker() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [amount, setAmount] = useState('');
  const [category, setCategory] = useState('Food');
  const [description, setDescription] = useState('');
  const [filter, setFilter] = useState('all');

  const addTransaction = () => {
    if (!amount || !description) return;
    const newTransaction: Transaction = {
      id: Date.now().toString(),
      amount: parseFloat(amount),
      category,
      description,
      date: new Date().toISOString().split('T')[0],
    };
    setTransactions([...transactions, newTransaction]);
    setAmount('');
    setDescription('');
  };

  const deleteTransaction = (id: string) => {
    setTransactions(transactions.filter(t => t.id !== id));
  };

  const total = transactions.reduce((sum, t) => sum + t.amount, 0);
  const filteredTransactions = filter === 'all'
    ? transactions
    : transactions.filter(t => t.category === filter);

  const categoryTotals = categories.map(cat => ({
    category: cat,
    total: transactions.filter(t => t.category === cat).reduce((sum, t) => sum + t.amount, 0)
  })).filter(c => c.total > 0);

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">Personal Finance Tracker</h1>

        {/* Add Transaction Form */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">Add Transaction</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <input
              type="number"
              placeholder="Amount ($)"
              value={amount}
              onChange={(e) => setAmount(e.target.value)}
              className="p-3 border rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            />
            <select
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="p-3 border rounded-lg focus:ring-2 focus:ring-blue-500"
            >
              {categories.map(cat => (
                <option key={cat} value={cat}>{cat}</option>
              ))}
            </select>
            <input
              type="text"
              placeholder="Description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="p-3 border rounded-lg focus:ring-2 focus:ring-blue-500"
            />
            <button
              onClick={addTransaction}
              className="bg-blue-600 text-white p-3 rounded-lg hover:bg-blue-700 transition-colors font-medium"
            >
              Add
            </button>
          </div>
        </div>

        {/* Summary Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
          <div className="bg-gradient-to-br from-blue-500 to-blue-600 rounded-xl p-6 text-white">
            <p className="text-sm opacity-80">Total Expenses</p>
            <p className="text-3xl font-bold">${total.toFixed(2)}</p>
          </div>
          <div className="bg-white rounded-xl shadow-sm p-6">
            <p className="text-sm text-gray-500 mb-1">Transactions</p>
            <p className="text-2xl font-bold text-gray-900">{transactions.length}</p>
          </div>
          <div className="bg-white rounded-xl shadow-sm p-6">
            <p className="text-sm text-gray-500 mb-1">Categories Used</p>
            <p className="text-2xl font-bold text-gray-900">{categoryTotals.length}</p>
          </div>
        </div>

        {/* Category Breakdown */}
        {categoryTotals.length > 0 && (
          <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
            <h2 className="text-lg font-semibold mb-4">Spending by Category</h2>
            <div className="space-y-3">
              {categoryTotals.map(({ category, total }) => (
                <div key={category} className="flex items-center gap-4">
                  <span className="w-24 text-sm font-medium">{category}</span>
                  <div className="flex-1 bg-gray-100 rounded-full h-4 overflow-hidden">
                    <div
                      className="h-full bg-blue-500 rounded-full transition-all duration-500"
                      style={{ width: `${Math.min((total / total) * 100, 100)}%` }}
                    />
                  </div>
                  <span className="w-20 text-sm text-right font-medium">${total.toFixed(2)}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Filter */}
        <div className="flex gap-2 mb-4">
          <button
            onClick={() => setFilter('all')}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              filter === 'all' ? 'bg-blue-600 text-white' : 'bg-white text-gray-700 hover:bg-gray-100'
            }`}
          >
            All
          </button>
          {categories.map(cat => (
            <button
              key={cat}
              onClick={() => setFilter(cat)}
              className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                filter === cat ? 'bg-blue-600 text-white' : 'bg-white text-gray-700 hover:bg-gray-100'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        {/* Transaction List */}
        <div className="bg-white rounded-xl shadow-sm">
          <div className="p-6 border-b">
            <h2 className="text-lg font-semibold">Recent Transactions</h2>
          </div>
          <div className="divide-y">
            {filteredTransactions.length === 0 ? (
              <div className="p-8 text-center text-gray-500">
                No transactions yet. Add your first one above!
              </div>
            ) : (
              filteredTransactions.map(transaction => (
                <div key={transaction.id} className="p-4 flex items-center justify-between hover:bg-gray-50">
                  <div className="flex items-center gap-4">
                    <div className="w-10 h-10 rounded-full bg-blue-100 flex items-center justify-center">
                      <span className="text-blue-600 font-semibold">
                        {transaction.category[0]}
                      </span>
                    </div>
                    <div>
                      <p className="font-medium text-gray-900">{transaction.description}</p>
                      <p className="text-sm text-gray-500">{transaction.date} • {transaction.category}</p>
                    </div>
                  </div>
                  <div className="flex items-center gap-4">
                    <span className="font-semibold text-gray-900">${transaction.amount.toFixed(2)}</span>
                    <button
                      onClick={() => deleteTransaction(transaction.id)}
                      className="text-red-500 hover:text-red-700 text-sm"
                    >
                      Delete
                    </button>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
'''

    def _habit_app_template(self, prompt: str, research: Dict, components: list) -> str:
        return '''"use client";

import { useState } from 'react';

interface Habit {
  id: string;
  name: string;
  streak: number;
  completedToday: boolean;
  history: string[];
}

export default function HabitTracker() {
  const [habits, setHabits] = useState<Habit[]>([
    { id: '1', name: 'Exercise', streak: 7, completedToday: false, history: [] },
    { id: '2', name: 'Read', streak: 12, completedToday: false, history: [] },
    { id: '3', name: 'Meditate', streak: 5, completedToday: false, history: [] },
  ]);
  const [newHabitName, setNewHabitName] = useState('');
  const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);

  const addHabit = () => {
    if (!newHabitName.trim()) return;
    const newHabit: Habit = {
      id: Date.now().toString(),
      name: newHabitName,
      streak: 0,
      completedToday: false,
      history: [],
    };
    setHabits([...habits, newHabit]);
    setNewHabitName('');
  };

  const toggleHabit = (id: string) => {
    setHabits(habits.map(habit => {
      if (habit.id === id) {
        const today = new Date().toISOString().split('T')[0];
        const newCompletedToday = !habit.completedToday;
        const newStreak = newCompletedToday ? habit.streak + 1 : Math.max(0, habit.streak - 1);
        return {
          ...habit,
          completedToday: newCompletedToday,
          streak: newStreak,
          history: [...habit.history, today],
        };
      }
      return habit;
    }));
  };

  const deleteHabit = (id: string) => {
    setHabits(habits.filter(h => h.id !== id));
  };

  const totalStreak = habits.reduce((sum, h) => sum + h.streak, 0);
  const completedToday = habits.filter(h => h.completedToday).length;

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-emerald-50 p-6">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Habit Tracker</h1>
        <p className="text-gray-600 mb-8">Build better habits, one day at a time</p>

        {/* Stats */}
        <div className="grid grid-cols-2 gap-4 mb-8">
          <div className="bg-white rounded-xl shadow-sm p-6">
            <p className="text-sm text-gray-500 mb-1">Total Streak Days</p>
            <p className="text-3xl font-bold text-green-600">{totalStreak}</p>
          </div>
          <div className="bg-white rounded-xl shadow-sm p-6">
            <p className="text-sm text-gray-500 mb-1">Completed Today</p>
            <p className="text-3xl font-bold text-gray-900">{completedToday}/{habits.length}</p>
          </div>
        </div>

        {/* Add Habit */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">Add New Habit</h2>
          <div className="flex gap-3">
            <input
              type="text"
              placeholder="Enter habit name..."
              value={newHabitName}
              onChange={(e) => setNewHabitName(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && addHabit()}
              className="flex-1 p-3 border rounded-lg focus:ring-2 focus:ring-green-500"
            />
            <button
              onClick={addHabit}
              className="bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700 transition-colors font-medium"
            >
              Add
            </button>
          </div>
        </div>

        {/* Habits List */}
        <div className="space-y-4">
          {habits.map(habit => (
            <div key={habit.id} className="bg-white rounded-xl shadow-sm p-6">
              <div className="flex items-center justify-between mb-4">
                <div className="flex items-center gap-4">
                  <button
                    onClick={() => toggleHabit(habit.id)}
                    className={`w-12 h-12 rounded-full flex items-center justify-center text-2xl transition-all ${
                      habit.completedToday
                        ? 'bg-green-500 text-white'
                        : 'bg-gray-100 text-gray-400 hover:bg-gray-200'
                    }`}
                  >
                    {habit.completedToday ? '✓' : '○'}
                  </button>
                  <div>
                    <h3 className={`font-semibold text-lg ${
                      habit.completedToday ? 'line-through text-gray-400' : 'text-gray-900'
                    }`}>
                      {habit.name}
                    </h3>
                    <p className="text-sm text-gray-500">
                      {habit.streak} day streak
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => deleteHabit(habit.id)}
                  className="text-red-500 hover:text-red-700 text-sm"
                >
                  Delete
                </button>
              </div>

              {/* Streak Visualization */}
              <div className="flex gap-1">
                {[...Array(7)].map((_, i) => (
                  <div
                    key={i}
                    className={`w-8 h-8 rounded ${
                      i < habit.streak % 7 || habit.streak >= 7
                        ? 'bg-green-500'
                        : 'bg-gray-100'
                    }`}
                  />
                ))}
              </div>
            </div>
          ))}
        </div>

        {habits.length === 0 && (
          <div className="text-center py-12 text-gray-500">
            No habits yet. Add your first habit above!
          </div>
        )}
      </div>
    </div>
  );
}
'''

    def _productivity_app_template(self, prompt: str, research: Dict, components: list) -> str:
        return '''"use client";

import { useState } from 'react';

interface Task {
  id: string;
  title: string;
  completed: boolean;
  priority: 'low' | 'medium' | 'high';
  createdAt: string;
}

export default function TaskPlanner() {
  const [tasks, setTasks] = useState<Task[]>([
    { id: '1', title: 'Review project proposal', completed: false, priority: 'high', createdAt: new Date().toISOString() },
    { id: '2', title: 'Send weekly report', completed: false, priority: 'medium', createdAt: new Date().toISOString() },
    { id: '3', title: 'Schedule team meeting', completed: true, priority: 'low', createdAt: new Date().toISOString() },
  ]);
  const [newTaskTitle, setNewTaskTitle] = useState('');
  const [priority, setPriority] = useState<'low' | 'medium' | 'high'>('medium');
  const [filter, setFilter] = useState<'all' | 'active' | 'completed'>('all');

  const addTask = () => {
    if (!newTaskTitle.trim()) return;
    const newTask: Task = {
      id: Date.now().toString(),
      title: newTaskTitle,
      completed: false,
      priority,
      createdAt: new Date().toISOString(),
    };
    setTasks([...tasks, newTask]);
    setNewTaskTitle('');
  };

  const toggleTask = (id: string) => {
    setTasks(tasks.map(task =>
      task.id === id ? { ...task, completed: !task.completed } : task
    ));
  };

  const deleteTask = (id: string) => {
    setTasks(tasks.filter(t => t.id !== id));
  };

  const filteredTasks = tasks.filter(task => {
    if (filter === 'active') return !task.completed;
    if (filter === 'completed') return task.completed;
    return true;
  });

  const sortedTasks = [...filteredTasks].sort((a, b) => {
    const priorityOrder = { high: 0, medium: 1, low: 2 };
    return priorityOrder[a.priority] - priorityOrder[b.priority];
  });

  const stats = {
    total: tasks.length,
    completed: tasks.filter(t => t.completed).length,
    active: tasks.filter(t => !t.completed).length,
    highPriority: tasks.filter(t => t.priority === 'high' && !t.completed).length,
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-purple-50 to-indigo-50 p-6">
      <div className="max-w-3xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Task Planner</h1>
        <p className="text-gray-600 mb-8">Stay organized, get things done</p>

        {/* Stats */}
        <div className="grid grid-cols-4 gap-4 mb-8">
          {[
            { label: 'Total', value: stats.total, color: 'bg-gray-100 text-gray-700' },
            { label: 'Active', value: stats.active, color: 'bg-blue-100 text-blue-700' },
            { label: 'Done', value: stats.completed, color: 'bg-green-100 text-green-700' },
            { label: 'Urgent', value: stats.highPriority, color: 'bg-red-100 text-red-700' },
          ].map(stat => (
            <div key={stat.label} className={`${stat.color} rounded-xl p-4 text-center`}>
              <p className="text-2xl font-bold">{stat.value}</p>
              <p className="text-sm">{stat.label}</p>
            </div>
          ))}
        </div>

        {/* Add Task */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <div className="flex gap-3">
            <input
              type="text"
              placeholder="What needs to be done?"
              value={newTaskTitle}
              onChange={(e) => setNewTaskTitle(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && addTask()}
              className="flex-1 p-3 border rounded-lg focus:ring-2 focus:ring-purple-500"
            />
            <select
              value={priority}
              onChange={(e) => setPriority(e.target.value as 'low' | 'medium' | 'high')}
              className="p-3 border rounded-lg"
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
            <button
              onClick={addTask}
              className="bg-purple-600 text-white px-6 py-3 rounded-lg hover:bg-purple-700 font-medium"
            >
              Add Task
            </button>
          </div>
        </div>

        {/* Filters */}
        <div className="flex gap-2 mb-4">
          {['all', 'active', 'completed'].map(f => (
            <button
              key={f}
              onClick={() => setFilter(f as typeof filter)}
              className={`px-4 py-2 rounded-lg text-sm font-medium capitalize ${
                filter === f ? 'bg-purple-600 text-white' : 'bg-white text-gray-700'
              }`}
            >
              {f}
            </button>
          ))}
        </div>

        {/* Task List */}
        <div className="space-y-3">
          {sortedTasks.map(task => (
            <div
              key={task.id}
              className={`bg-white rounded-xl shadow-sm p-4 flex items-center gap-4 ${
                task.completed ? 'opacity-60' : ''
              }`}
            >
              <button
                onClick={() => toggleTask(task.id)}
                className={`w-6 h-6 rounded-full border-2 flex items-center justify-center ${
                  task.completed
                    ? 'bg-green-500 border-green-500 text-white'
                    : 'border-gray-300 hover:border-purple-500'
                }`}
              >
                {task.completed && '✓'}
              </button>
              <div className="flex-1">
                <p className={`font-medium ${task.completed ? 'line-through text-gray-400' : 'text-gray-900'}`}>
                  {task.title}
                </p>
              </div>
              <span className={`px-3 py-1 rounded-full text-xs font-medium ${
                task.priority === 'high' ? 'bg-red-100 text-red-700' :
                task.priority === 'medium' ? 'bg-yellow-100 text-yellow-700' :
                'bg-gray-100 text-gray-600'
              }`}>
                {task.priority}
              </span>
              <button
                onClick={() => deleteTask(task.id)}
                className="text-red-500 hover:text-red-700"
              >
                ×
              </button>
            </div>
          ))}
        </div>

        {sortedTasks.length === 0 && (
          <div className="text-center py-12 text-gray-500">
            {filter === 'all' ? 'No tasks yet. Add your first task above!' : `No ${filter} tasks`}
          </div>
        )}
      </div>
    </div>
  );
}
'''

    def _health_app_template(self, prompt: str, research: Dict, components: list) -> str:
        return '''"use client";

import { useState } from 'react';

interface HealthEntry {
  id: string;
  type: 'mood' | 'sleep' | 'exercise' | 'water';
  value: number;
  note: string;
  date: string;
}

const moodEmojis = ['😢', '😕', '😐', '🙂', '😊'];
const moodLabels = ['Terrible', 'Bad', 'Okay', 'Good', 'Great'];

export default function HealthTracker() {
  const [entries, setEntries] = useState<HealthEntry[]>([]);
  const [mood, setMood] = useState(3);
  const [sleepHours, setSleepHours] = useState(7);
  const [exercise, setExercise] = useState(30);
  const [water, setWater] = useState(4);
  const [note, setNote] = useState('');

  const addEntry = (type: 'mood' | 'sleep' | 'exercise' | 'water', value: number) => {
    const entry: HealthEntry = {
      id: Date.now().toString(),
      type,
      value,
      note,
      date: new Date().toISOString().split('T')[0],
    };
    setEntries([...entries, entry]);
    setNote('');
  };

  const todayEntries = entries.filter(e => e.date === new Date().toISOString().split('T')[0]);
  const avgMood = todayEntries.filter(e => e.type === 'mood').reduce((sum, e) => sum + e.value, 0) / (todayEntries.filter(e => e.type === 'mood').length || 1);
  const totalWater = todayEntries.filter(e => e.type === 'water').reduce((sum, e) => sum + e.value, 0);
  const totalExercise = todayEntries.filter(e => e.type === 'exercise').reduce((sum, e) => sum + e.value, 0);

  return (
    <div className="min-h-screen bg-gradient-to-br from-pink-50 to-orange-50 p-6">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Health Tracker</h1>
        <p className="text-gray-600 mb-8">Track your daily health and wellness</p>

        {/* Today's Summary */}
        <div className="grid grid-cols-3 gap-4 mb-8">
          <div className="bg-white rounded-xl shadow-sm p-6 text-center">
            <span className="text-4xl mb-2 block">{moodEmojis[Math.round(avgMood) - 1] || '😐'}</span>
            <p className="text-sm text-gray-500">Avg Mood</p>
            <p className="text-lg font-semibold">{moodLabels[Math.round(avgMood) - 1] || 'Okay'}</p>
          </div>
          <div className="bg-white rounded-xl shadow-sm p-6 text-center">
            <p className="text-3xl mb-1">💧</p>
            <p className="text-sm text-gray-500">Water</p>
            <p className="text-lg font-semibold">{totalWater}/8 glasses</p>
          </div>
          <div className="bg-white rounded-xl shadow-sm p-6 text-center">
            <p className="text-3xl mb-1">🏃</p>
            <p className="text-sm text-gray-500">Exercise</p>
            <p className="text-lg font-semibold">{totalExercise} min</p>
          </div>
        </div>

        {/* Mood Tracker */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">How are you feeling?</h2>
          <div className="flex justify-between mb-4">
            {moodEmojis.map((emoji, i) => (
              <button
                key={i}
                onClick={() => setMood(i + 1)}
                className={`text-4xl p-2 rounded-full transition-all ${
                  mood === i + 1 ? 'bg-pink-100 scale-125' : 'hover:bg-gray-100'
                }`}
              >
                {emoji}
              </button>
            ))}
          </div>
          <p className="text-center text-gray-600">{moodLabels[mood - 1]}</p>
          <button
            onClick={() => addEntry('mood', mood)}
            className="w-full mt-4 bg-pink-500 text-white py-3 rounded-lg hover:bg-pink-600 font-medium"
          >
            Log Mood
          </button>
        </div>

        {/* Quick Trackers */}
        <div className="grid grid-cols-2 gap-4 mb-6">
          <div className="bg-white rounded-xl shadow-sm p-6">
            <h3 className="font-semibold mb-4">Sleep (hours)</h3>
            <input
              type="range"
              min="0"
              max="12"
              value={sleepHours}
              onChange={(e) => setSleepHours(parseInt(e.target.value))}
              className="w-full"
            />
            <p className="text-center text-2xl font-bold mt-2">{sleepHours}h</p>
            <button
              onClick={() => addEntry('sleep', sleepHours)}
              className="w-full mt-4 bg-purple-500 text-white py-2 rounded-lg hover:bg-purple-600"
            >
              Log Sleep
            </button>
          </div>
          <div className="bg-white rounded-xl shadow-sm p-6">
            <h3 className="font-semibold mb-4">Exercise (min)</h3>
            <input
              type="range"
              min="0"
              max="120"
              value={exercise}
              onChange={(e) => setExercise(parseInt(e.target.value))}
              className="w-full"
            />
            <p className="text-center text-2xl font-bold mt-2">{exercise}m</p>
            <button
              onClick={() => addEntry('exercise', exercise)}
              className="w-full mt-4 bg-orange-500 text-white py-2 rounded-lg hover:bg-orange-600"
            >
              Log Exercise
            </button>
          </div>
        </div>

        {/* Water Tracker */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">💧 Water Intake</h2>
          <div className="flex gap-2 mb-4">
            {[1, 2, 3, 4, 5, 6, 7, 8].map(i => (
              <button
                key={i}
                onClick={() => setWater(i)}
                className={`w-10 h-10 rounded-full text-lg transition-all ${
                  i <= water ? 'bg-blue-500 text-white' : 'bg-gray-100'
                }`}
              >
                {i <= water ? '💧' : '○'}
              </button>
            ))}
          </div>
          <button
            onClick={() => addEntry('water', 1)}
            className="w-full bg-blue-500 text-white py-3 rounded-lg hover:bg-blue-600"
          >
            + Add Glass
          </button>
        </div>

        {/* Recent Entries */}
        <div className="bg-white rounded-xl shadow-sm p-6">
          <h2 className="text-lg font-semibold mb-4">Recent Entries</h2>
          {entries.length === 0 ? (
            <p className="text-gray-500 text-center py-4">No entries yet today</p>
          ) : (
            <div className="space-y-3">
              {entries.slice(-5).reverse().map(entry => (
                <div key={entry.id} className="flex items-center justify-between py-2 border-b">
                  <div className="flex items-center gap-3">
                    <span className="text-2xl">
                      {entry.type === 'mood' ? moodEmojis[entry.value - 1] :
                       entry.type === 'sleep' ? '😴' :
                       entry.type === 'exercise' ? '🏃' : '💧'}
                    </span>
                    <div>
                      <p className="font-medium capitalize">{entry.type}</p>
                      <p className="text-sm text-gray-500">{entry.date}</p>
                    </div>
                  </div>
                  <span className="font-semibold">
                    {entry.type === 'mood' ? moodLabels[entry.value - 1] :
                     entry.type === 'sleep' ? `${entry.value}h` :
                     `${entry.value}${entry.type === 'water' ? ' glasses' : ' min'}`}
                  </span>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
'''

    def _education_app_template(self, prompt: str, research: Dict, components: list) -> str:
        return '''"use client";

import { useState } from 'react';

interface Card {
  id: string;
  front: string;
  back: string;
}

interface Deck {
  id: string;
  name: string;
  cards: Card[];
}

export default function FlashcardApp() {
  const [decks, setDecks] = useState<Deck[]>([
    {
      id: '1',
      name: 'Spanish Vocabulary',
      cards: [
        { id: '1', front: 'Hello', back: 'Hola' },
        { id: '2', front: 'Goodbye', back: 'Adiós' },
        { id: '3', front: 'Thank you', back: 'Gracias' },
      ]
    }
  ]);
  const [selectedDeck, setSelectedDeck] = useState<Deck | null>(decks[0]);
  const [currentCardIndex, setCurrentCardIndex] = useState(0);
  const [isFlipped, setIsFlipped] = useState(false);
  const [newDeckName, setNewDeckName] = useState('');
  const [newFront, setNewFront] = useState('');
  const [newBack, setNewBack] = useState('');

  const addDeck = () => {
    if (!newDeckName.trim()) return;
    const newDeck: Deck = { id: Date.now().toString(), name: newDeckName, cards: [] };
    setDecks([...decks, newDeck]);
    setNewDeckName('');
  };

  const addCard = () => {
    if (!newFront.trim() || !newBack.trim() || !selectedDeck) return;
    const newCard: Card = { id: Date.now().toString(), front: newFront, back: newBack };
    const updatedDeck = { ...selectedDeck, cards: [...selectedDeck.cards, newCard] };
    setDecks(decks.map(d => d.id === updatedDeck.id ? updatedDeck : d));
    setSelectedDeck(updatedDeck);
    setNewFront('');
    setNewBack('');
  };

  const flipCard = () => setIsFlipped(!isFlipped);
  const nextCard = () => {
    if (selectedDeck) {
      setCurrentCardIndex((currentCardIndex + 1) % selectedDeck.cards.length);
      setIsFlipped(false);
    }
  };
  const prevCard = () => {
    if (selectedDeck) {
      setCurrentCardIndex((currentCardIndex - 1 + selectedDeck.cards.length) % selectedDeck.cards.length);
      setIsFlipped(false);
    }
  };

  const currentCard = selectedDeck?.cards[currentCardIndex];

  return (
    <div className="min-h-screen bg-gradient-to-br from-yellow-50 to-amber-50 p-6">
      <div className="max-w-3xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Flashcard Study App</h1>
        <p className="text-gray-600 mb-8">Learn with spaced repetition</p>

        {/* Deck Selection */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">Select Deck</h2>
          <div className="flex flex-wrap gap-2 mb-4">
            {decks.map(deck => (
              <button
                key={deck.id}
                onClick={() => { setSelectedDeck(deck); setCurrentCardIndex(0); setIsFlipped(false); }}
                className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                  selectedDeck?.id === deck.id
                    ? 'bg-amber-500 text-white'
                    : 'bg-gray-100 hover:bg-gray-200'
                }`}
              >
                {deck.name} ({deck.cards.length})
              </button>
            ))}
          </div>
          <div className="flex gap-2">
            <input
              type="text"
              placeholder="New deck name..."
              value={newDeckName}
              onChange={(e) => setNewDeckName(e.target.value)}
              className="flex-1 p-3 border rounded-lg"
            />
            <button
              onClick={addDeck}
              className="bg-amber-500 text-white px-6 py-3 rounded-lg hover:bg-amber-600 font-medium"
            >
              Add Deck
            </button>
          </div>
        </div>

        {/* Flashcard Display */}
        {selectedDeck && selectedDeck.cards.length > 0 ? (
          <div className="mb-6">
            <div className="text-center mb-4">
              <span className="text-gray-500">Card {currentCardIndex + 1} of {selectedDeck.cards.length}</span>
            </div>

            <div
              onClick={flipCard}
              className="bg-white rounded-xl shadow-lg p-12 text-center cursor-pointer min-h-[250px] flex items-center justify-center mb-4 transition-transform hover:scale-[1.02]"
            >
              <p className="text-3xl font-semibold text-gray-900">
                {isFlipped ? currentCard?.back : currentCard?.front}
              </p>
            </div>

            <p className="text-center text-gray-500 mb-4">
              {isFlipped ? 'Click to see question' : 'Click to reveal answer'}
            </p>

            <div className="flex justify-center gap-4">
              <button
                onClick={prevCard}
                className="px-6 py-3 bg-gray-100 rounded-lg hover:bg-gray-200 font-medium"
              >
                Previous
              </button>
              <button
                onClick={flipCard}
                className="px-8 py-3 bg-amber-500 text-white rounded-lg hover:bg-amber-600 font-medium"
              >
                {isFlipped ? 'Show Question' : 'Show Answer'}
              </button>
              <button
                onClick={nextCard}
                className="px-6 py-3 bg-gray-100 rounded-lg hover:bg-gray-200 font-medium"
              >
                Next
              </button>
            </div>
          </div>
        ) : (
          <div className="bg-white rounded-xl shadow-sm p-12 text-center mb-6">
            <p className="text-gray-500">No cards in this deck. Add one below!</p>
          </div>
        )}

        {/* Add Card */}
        {selectedDeck && (
          <div className="bg-white rounded-xl shadow-sm p-6">
            <h2 className="text-lg font-semibold mb-4">Add New Card</h2>
            <div className="grid grid-cols-2 gap-4 mb-4">
              <input
                type="text"
                placeholder="Front (question)"
                value={newFront}
                onChange={(e) => setNewFront(e.target.value)}
                className="p-3 border rounded-lg"
              />
              <input
                type="text"
                placeholder="Back (answer)"
                value={newBack}
                onChange={(e) => setNewBack(e.target.value)}
                className="p-3 border rounded-lg"
              />
            </div>
            <button
              onClick={addCard}
              className="w-full bg-amber-500 text-white py-3 rounded-lg hover:bg-amber-600 font-medium"
            >
              Add Card
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
'''

    def _lifestyle_app_template(self, prompt: str, research: Dict, components: list) -> str:
        return '''"use client";

import { useState } from 'react';

interface Recipe {
  id: string;
  name: string;
  category: string;
  prepTime: number;
  rating: number;
  ingredients: string[];
  instructions: string;
}

const categories = ['Breakfast', 'Lunch', 'Dinner', 'Snack', 'Dessert'];

export default function RecipeManager() {
  const [recipes, setRecipes] = useState<Recipe[]>([
    {
      id: '1',
      name: 'Avocado Toast',
      category: 'Breakfast',
      prepTime: 10,
      rating: 5,
      ingredients: ['2 slices bread', '1 avocado', 'salt', 'pepper', 'olive oil'],
      instructions: 'Toast bread, mash avocado, spread on toast, season with salt and pepper, drizzle with olive oil.',
    },
    {
      id: '2',
      name: 'Caesar Salad',
      category: 'Lunch',
      prepTime: 15,
      rating: 4,
      ingredients: ['romaine lettuce', 'parmesan', 'croutons', 'caesar dressing'],
      instructions: 'Chop lettuce, add dressing, top with parmesan and croutons.',
    },
  ]);
  const [selectedRecipe, setSelectedRecipe] = useState<Recipe | null>(null);
  const [search, setSearch] = useState('');
  const [filterCategory, setFilterCategory] = useState('all');

  const filteredRecipes = recipes.filter(recipe => {
    const matchesSearch = recipe.name.toLowerCase().includes(search.toLowerCase());
    const matchesCategory = filterCategory === 'all' || recipe.category === filterCategory;
    return matchesSearch && matchesCategory;
  });

  const avgRating = recipes.length > 0
    ? (recipes.reduce((sum, r) => sum + r.rating, 0) / recipes.length).toFixed(1)
    : '0';

  return (
    <div className="min-h-screen bg-gradient-to-br from-orange-50 to-red-50 p-6">
      <div className="max-w-4xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Recipe Manager</h1>
        <p className="text-gray-600 mb-8">Organize your favorite recipes</p>

        {/* Stats */}
        <div className="grid grid-cols-4 gap-4 mb-8">
          <div className="bg-white rounded-xl shadow-sm p-4 text-center">
            <p className="text-3xl font-bold text-orange-600">{recipes.length}</p>
            <p className="text-sm text-gray-500">Recipes</p>
          </div>
          <div className="bg-white rounded-xl shadow-sm p-4 text-center">
            <p className="text-3xl font-bold text-yellow-500">⭐{avgRating}</p>
            <p className="text-sm text-gray-500">Avg Rating</p>
          </div>
          <div className="bg-white rounded-xl shadow-sm p-4 text-center">
            <p className="text-3xl font-bold text-green-600">
              {recipes.filter(r => r.category === 'Breakfast').length}
            </p>
            <p className="text-sm text-gray-500">Breakfast</p>
          </div>
          <div className="bg-white rounded-xl shadow-sm p-4 text-center">
            <p className="text-3xl font-bold text-red-600">
              {recipes.filter(r => r.prepTime < 15).length}
            </p>
            <p className="text-sm text-gray-500">Quick Meals</p>
          </div>
        </div>

        {/* Search and Filter */}
        <div className="flex gap-4 mb-6">
          <input
            type="text"
            placeholder="Search recipes..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="flex-1 p-3 border rounded-lg"
          />
          <select
            value={filterCategory}
            onChange={(e) => setFilterCategory(e.target.value)}
            className="p-3 border rounded-lg"
          >
            <option value="all">All Categories</option>
            {categories.map(cat => (
              <option key={cat} value={cat}>{cat}</option>
            ))}
          </select>
        </div>

        {/* Recipe Grid */}
        <div className="grid md:grid-cols-2 gap-4 mb-6">
          {filteredRecipes.map(recipe => (
            <div
              key={recipe.id}
              onClick={() => setSelectedRecipe(recipe)}
              className="bg-white rounded-xl shadow-sm p-6 cursor-pointer hover:shadow-md transition-shadow"
            >
              <div className="flex justify-between items-start mb-3">
                <h3 className="text-lg font-semibold text-gray-900">{recipe.name}</h3>
                <span className="text-yellow-500">{'⭐'.repeat(recipe.rating)}</span>
              </div>
              <div className="flex gap-3 text-sm text-gray-500 mb-3">
                <span>⏱️ {recipe.prepTime} min</span>
                <span>📁 {recipe.category}</span>
              </div>
              <p className="text-gray-600 text-sm line-clamp-2">{recipe.instructions}</p>
            </div>
          ))}
        </div>

        {/* Recipe Detail Modal */}
        {selectedRecipe && (
          <div className="fixed inset-0 bg-black/50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-2xl max-w-lg w-full max-h-[90vh] overflow-y-auto">
              <div className="p-6">
                <div className="flex justify-between items-start mb-4">
                  <h2 className="text-2xl font-bold text-gray-900">{selectedRecipe.name}</h2>
                  <button
                    onClick={() => setSelectedRecipe(null)}
                    className="text-gray-400 hover:text-gray-600"
                  >
                    ×
                  </button>
                </div>
                <div className="flex gap-3 text-sm text-gray-500 mb-6">
                  <span>⏱️ {selectedRecipe.prepTime} min</span>
                  <span>📁 {selectedRecipe.category}</span>
                  <span>{'⭐'.repeat(selectedRecipe.rating)}</span>
                </div>

                <h3 className="font-semibold mb-2">Ingredients</h3>
                <ul className="list-disc list-inside text-gray-700 mb-6">
                  {selectedRecipe.ingredients.map((ing, i) => (
                    <li key={i}>{ing}</li>
                  ))}
                </ul>

                <h3 className="font-semibold mb-2">Instructions</h3>
                <p className="text-gray-700">{selectedRecipe.instructions}</p>
              </div>
            </div>
          </div>
        )}

        {filteredRecipes.length === 0 && (
          <div className="text-center py-12 text-gray-500">
            No recipes found. Try adjusting your search or filter.
          </div>
        )}
      </div>
    </div>
  );
}
'''

    def _generic_app_template(self, prompt: str, research: Dict, components: list) -> str:
        """Generic app template for any app type"""
        return '''"use client";

import { useState } from 'react';

interface Item {
  id: string;
  title: string;
  description: string;
  createdAt: string;
}

export default function GenericApp() {
  const [items, setItems] = useState<Item[]>([]);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [selectedItem, setSelectedItem] = useState<Item | null>(null);

  const addItem = () => {
    if (!title.trim()) return;
    const newItem: Item = {
      id: Date.now().toString(),
      title,
      description,
      createdAt: new Date().toISOString().split('T')[0],
    };
    setItems([...items, newItem]);
    setTitle('');
    setDescription('');
  };

  const deleteItem = (id: string) => {
    setItems(items.filter(item => item.id !== id));
    if (selectedItem?.id === id) setSelectedItem(null);
  };

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-2xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">My App</h1>

        {/* Add Form */}
        <div className="bg-white rounded-xl shadow-sm p-6 mb-6">
          <h2 className="text-lg font-semibold mb-4">Add New Item</h2>
          <div className="space-y-4">
            <input
              type="text"
              placeholder="Title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full p-3 border rounded-lg"
            />
            <textarea
              placeholder="Description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full p-3 border rounded-lg min-h-[100px]"
            />
            <button
              onClick={addItem}
              className="w-full bg-blue-600 text-white py-3 rounded-lg hover:bg-blue-700 font-medium"
            >
              Add Item
            </button>
          </div>
        </div>

        {/* Items List */}
        <div className="space-y-4">
          {items.map(item => (
            <div
              key={item.id}
              onClick={() => setSelectedItem(item)}
              className="bg-white rounded-xl shadow-sm p-6 cursor-pointer hover:shadow-md transition-shadow"
            >
              <h3 className="font-semibold text-lg text-gray-900">{item.title}</h3>
              <p className="text-gray-600 mt-2 line-clamp-2">{item.description}</p>
              <div className="flex justify-between items-center mt-4">
                <span className="text-sm text-gray-500">{item.createdAt}</span>
                <button
                  onClick={(e) => { e.stopPropagation(); deleteItem(item.id); }}
                  className="text-red-500 hover:text-red-700 text-sm"
                >
                  Delete
                </button>
              </div>
            </div>
          ))}
        </div>

        {items.length === 0 && (
          <div className="text-center py-12 text-gray-500">
            No items yet. Add your first one above!
          </div>
        )}
      </div>
    </div>
  );
}
'''

    def _generate_types(self, app_type: str, research: Dict) -> str:
        """Generate TypeScript type definitions"""
        models = research.get('data_models', ['Item'])

        types = f"""// Type definitions for {app_type} app

export interface {models[0] if models else 'Item'} {{
  id: string;
  createdAt: string;
  updatedAt: string;
}}
"""
        return types

    def _generate_config(self, app_name: str, app_type: str) -> Dict[str, str]:
        """Generate package.json and other config"""
        return {
            "name": app_name.lower().replace(" ", "-"),
            "version": "1.0.0",
            "private": True
        }

    def _get_fallback_response(self, prompt: str) -> Dict[str, Any]:
        """Fallback response when code generation fails"""
        return {
            "name": "My App",
            "description": prompt[:100],
            "code": self._generic_app_template(prompt, {}, []),
            "types": "",
            "config": {},
            "app_type": "general",
            "components": [],
            "message": "Code generation complete (fallback mode)"
        }
