'use client';

import { useState } from 'react';
import { useSession } from 'next-auth/react';
import Link from 'next/link';
import {
  Search,
  Sparkles,
  GitFork,
  Heart,
  Clock,
  Filter,
  Grid3X3,
  List,
  TrendingUp,
  Loader2,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Card, CardContent, CardDescription, CardFooter, CardHeader } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';
import { useGalleryStore, type ForgedApp } from '@/lib/stores';

const categories = [
  { value: 'all', label: 'All Apps' },
  { value: 'finance', label: 'Finance' },
  { value: 'health', label: 'Health & Fitness' },
  { value: 'productivity', label: 'Productivity' },
  { value: 'education', label: 'Education' },
  { value: 'lifestyle', label: 'Lifestyle' },
];

const sampleApps: ForgedApp[] = [
  {
    id: '1',
    name: 'Budget Tracker Pro',
    description: 'Personal finance tracker with CSV import, expense categorization, and AI insights',
    prompt: '',
    code: '',
    status: 'deployed',
    createdAt: '2024-03-01T10:00:00Z',
    updatedAt: '2024-03-01T10:00:00Z',
    author: 'alex_dev',
    forkedFrom: undefined,
  },
  {
    id: '2',
    name: 'Habit Streak Builder',
    description: 'Build daily habits with streak tracking, PWA push notifications, and weekly reports',
    prompt: '',
    code: '',
    status: 'deployed',
    createdAt: '2024-03-02T10:00:00Z',
    updatedAt: '2024-03-02T10:00:00Z',
    author: 'sarah_codes',
    forkedFrom: undefined,
  },
  {
    id: '3',
    name: 'Daily Planner AI',
    description: 'Smart daily planner with calendar sync, task prioritization, and focus timers',
    prompt: '',
    code: '',
    status: 'deployed',
    createdAt: '2024-03-03T10:00:00Z',
    updatedAt: '2024-03-03T10:00:00Z',
    author: 'mike_builds',
    forkedFrom: undefined,
  },
  {
    id: '4',
    name: 'Health Dashboard',
    description: 'Track health metrics, mood, sleep, and exercise with beautiful visualizations',
    prompt: '',
    code: '',
    status: 'deployed',
    createdAt: '2024-03-04T10:00:00Z',
    updatedAt: '2024-03-04T10:00:00Z',
    author: 'fit_dev',
    forkedFrom: undefined,
  },
  {
    id: '5',
    name: 'Study Planner Pro',
    description: 'Study schedule planner with flashcard system, progress tracking, and AI tutoring',
    prompt: '',
    code: '',
    status: 'deployed',
    createdAt: '2024-03-05T10:00:00Z',
    updatedAt: '2024-03-05T10:00:00Z',
    author: 'study_guru',
    forkedFrom: undefined,
  },
  {
    id: '6',
    name: 'Recipe Manager',
    description: 'Personal recipe manager with meal planning, shopping lists, and nutrition tracking',
    prompt: '',
    code: '',
    status: 'deployed',
    createdAt: '2024-03-06T10:00:00Z',
    updatedAt: '2024-03-06T10:00:00Z',
    author: 'chef_code',
    forkedFrom: undefined,
  },
];

const gradients = [
  'from-blue-500 to-cyan-500',
  'from-green-500 to-emerald-500',
  'from-purple-500 to-pink-500',
  'from-orange-500 to-red-500',
  'from-yellow-500 to-orange-500',
  'from-indigo-500 to-purple-500',
];

export default function GalleryPage() {
  const { data: session } = useSession();
  const [searchQuery, setSearchQuery] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('all');
  const [viewMode, setViewMode] = useState<'grid' | 'list'>('grid');

  const filteredApps = sampleApps.filter((app) => {
    const matchesSearch =
      app.name.toLowerCase().includes(searchQuery.toLowerCase()) ||
      app.description.toLowerCase().includes(searchQuery.toLowerCase()) ||
      app.author.toLowerCase().includes(searchQuery.toLowerCase());
    return matchesSearch;
  });

  return (
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="sticky top-0 z-50 border-b bg-background/95 backdrop-blur">
        <div className="container mx-auto px-4">
          <div className="flex h-16 items-center justify-between">
            <Link href="/" className="flex items-center gap-2">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                <Sparkles className="h-5 w-5" />
              </div>
              <span className="text-xl font-bold gradient-text">Life Forge AI</span>
            </Link>
            <div className="flex items-center gap-2">
              {session ? (
                <Button asChild>
                  <Link href="/dashboard">Dashboard</Link>
                </Button>
              ) : (
                <Button asChild>
                  <Link href="/api/auth/signin">Sign In</Link>
                </Button>
              )}
            </div>
          </div>
        </div>
      </header>

      <div className="container mx-auto px-4 py-6">
        {/* Page Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-8">
          <div>
            <h1 className="text-3xl font-bold mb-2">Community Gallery</h1>
            <p className="text-muted-foreground">
              Browse, fork, and deploy apps forged by the community
            </p>
          </div>
          <Button className="gap-2" asChild>
            <Link href="/dashboard">
              <Sparkles className="h-4 w-4" />
              Forge Your Own
            </Link>
          </Button>
        </div>

        {/* Filters */}
        <div className="flex flex-col md:flex-row gap-4 mb-6">
          <div className="relative flex-1">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-muted-foreground" />
            <Input
              placeholder="Search apps..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              className="pl-10"
            />
          </div>

          <div className="flex items-center gap-2">
            {/* Category filter */}
            <DropdownMenu>
              <DropdownMenuTrigger asChild>
                <Button variant="outline" className="gap-2">
                  <Filter className="h-4 w-4" />
                  {categories.find((c) => c.value === selectedCategory)?.label || 'All Apps'}
                </Button>
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end">
                {categories.map((category) => (
                  <DropdownMenuItem
                    key={category.value}
                    onClick={() => setSelectedCategory(category.value)}
                  >
                    {category.label}
                  </DropdownMenuItem>
                ))}
              </DropdownMenuContent>
            </DropdownMenu>

            {/* View mode toggle */}
            <div className="flex border rounded-md overflow-hidden">
              <Button
                variant={viewMode === 'grid' ? 'secondary' : 'ghost'}
                size="icon"
                className="rounded-none h-10 w-10"
                onClick={() => setViewMode('grid')}
              >
                <Grid3X3 className="h-4 w-4" />
              </Button>
              <Button
                variant={viewMode === 'list' ? 'secondary' : 'ghost'}
                size="icon"
                className="rounded-none h-10 w-10"
                onClick={() => setViewMode('list')}
              >
                <List className="h-4 w-4" />
              </Button>
            </div>
          </div>
        </div>

        {/* Tabs */}
        <Tabs defaultValue="trending" className="mb-6">
          <TabsList>
            <TabsTrigger value="trending" className="gap-2">
              <TrendingUp className="h-4 w-4" />
              Trending
            </TabsTrigger>
            <TabsTrigger value="recent" className="gap-2">
              <Clock className="h-4 w-4" />
              Recent
            </TabsTrigger>
            <TabsTrigger value="mine" className="gap-2">
              <Sparkles className="h-4 w-4" />
              My Apps
            </TabsTrigger>
          </TabsList>

          <TabsContent value="trending" className="mt-6">
            {filteredApps.length === 0 ? (
              <div className="text-center py-12">
                <Sparkles className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                <p className="text-muted-foreground">No apps found matching your search</p>
              </div>
            ) : viewMode === 'grid' ? (
              <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
                {filteredApps.map((app, i) => (
                  <Card
                    key={app.id}
                    className="group overflow-hidden hover:shadow-xl transition-all duration-300 cursor-pointer"
                  >
                    <div className={`h-32 bg-gradient-to-br ${gradients[i % gradients.length]} relative`}>
                      <div className="absolute inset-0 flex items-center justify-center">
                        <div className="w-16 h-16 rounded-2xl bg-white/20 backdrop-blur flex items-center justify-center">
                          <Sparkles className="h-8 w-8 text-white" />
                        </div>
                      </div>
                      <Badge className="absolute top-3 right-3 bg-white/20 backdrop-blur text-white border-0">
                        {app.status}
                      </Badge>
                    </div>
                    <CardHeader>
                      <CardTitle className="group-hover:text-primary transition-colors">
                        {app.name}
                      </CardTitle>
                      <CardDescription className="line-clamp-2">{app.description}</CardDescription>
                    </CardHeader>
                    <CardContent>
                      <div className="flex items-center justify-between text-sm">
                        <span className="text-muted-foreground">by {app.author}</span>
                        <div className="flex items-center gap-3">
                          <span className="flex items-center gap-1 text-muted-foreground">
                            <GitFork className="h-4 w-4" />
                            {Math.floor(Math.random() * 500) + 50}
                          </span>
                          <span className="flex items-center gap-1 text-muted-foreground">
                            <Heart className="h-4 w-4" />
                            {Math.floor(Math.random() * 200) + 10}
                          </span>
                        </div>
                      </div>
                    </CardContent>
                    <CardFooter className="gap-2">
                      <Button className="flex-1 gap-2" asChild>
                        <Link href={`/gallery/${app.id}`}>
                          <GitFork className="h-4 w-4" />
                          Fork
                        </Link>
                      </Button>
                      <Button variant="outline" className="gap-2" asChild>
                        <Link href={`/gallery/${app.id}/preview`}>
                          Preview
                        </Link>
                      </Button>
                    </CardFooter>
                  </Card>
                ))}
              </div>
            ) : (
              <div className="space-y-4">
                {filteredApps.map((app, i) => (
                  <Card key={app.id} className="hover:shadow-lg transition-shadow">
                    <CardContent className="flex items-center gap-4 p-4">
                      <div className={`h-16 w-16 rounded-xl bg-gradient-to-br ${gradients[i % gradients.length]} flex items-center justify-center flex-shrink-0`}>
                        <Sparkles className="h-6 w-6 text-white" />
                      </div>
                      <div className="flex-1 min-w-0">
                        <div className="flex items-center gap-2">
                          <h3 className="font-semibold truncate">{app.name}</h3>
                          <Badge variant="secondary" className="text-xs">
                            {app.status}
                          </Badge>
                        </div>
                        <p className="text-sm text-muted-foreground truncate">{app.description}</p>
                        <div className="flex items-center gap-4 mt-1 text-xs text-muted-foreground">
                          <span>by {app.author}</span>
                          <span className="flex items-center gap-1">
                            <GitFork className="h-3 w-3" />
                            {Math.floor(Math.random() * 500) + 50}
                          </span>
                        </div>
                      </div>
                      <div className="flex gap-2 flex-shrink-0">
                        <Button size="sm" className="gap-2" asChild>
                          <Link href={`/gallery/${app.id}`}>
                            <GitFork className="h-4 w-4" />
                            Fork
                          </Link>
                        </Button>
                      </div>
                    </CardContent>
                  </Card>
                ))}
              </div>
            )}
          </TabsContent>

          <TabsContent value="recent">
            <div className="text-center py-12">
              <Clock className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
              <p className="text-muted-foreground">Recently forged apps will appear here</p>
            </div>
          </TabsContent>

          <TabsContent value="mine">
            {session ? (
              <div className="text-center py-12">
                <Sparkles className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                <p className="text-muted-foreground mb-4">Sign in to see your forged apps</p>
                <Button asChild>
                  <Link href="/dashboard">Go to Dashboard</Link>
                </Button>
              </div>
            ) : (
              <div className="text-center py-12">
                <Sparkles className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
                <p className="text-muted-foreground mb-4">Sign in to see your forged apps</p>
                <Button asChild>
                  <Link href="/api/auth/signin">Sign In</Link>
                </Button>
              </div>
            )}
          </TabsContent>
        </Tabs>
      </div>
    </div>
  );
}
