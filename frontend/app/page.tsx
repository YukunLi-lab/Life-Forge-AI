'use client';

import { useSession, signIn, signOut } from 'next-auth/react';
import { useState, useEffect } from 'react';
import Link from 'next/link';
import {
  Sparkles,
  Code2,
  GalleryHorizontal,
  Zap,
  ArrowRight,
  Github,
  Menu,
  X,
  Moon,
  Sun,
  Monitor,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { ModeToggle } from '@/components/mode-toggle';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuTrigger,
} from '@/components/ui/dropdown-menu';

const features = [
  {
    icon: <Sparkles className="h-10 w-10 text-primary" />,
    title: 'Natural Language Forge',
    description:
      'Describe your need in plain English. Get a complete full-stack Next.js application with charts, auth, and notifications.',
  },
  {
    icon: <Code2 className="h-10 w-10 text-green-500" />,
    title: 'Multi-Agent Swarm',
    description:
      'Four specialized AI agents work in parallel: Researcher, Coder, Tester, and Deployer deliver production-ready code.',
  },
  {
    icon: <Zap className="h-10 w-10 text-yellow-500" />,
    title: 'Live Preview & Edit',
    description:
      'Embedded Monaco editor with iframe preview. See changes in real-time as you refine your generated app.',
  },
  {
    icon: <GalleryHorizontal className="h-10 w-10 text-purple-500" />,
    title: 'Community Gallery',
    description:
      'Browse, fork, and share user-forged life apps. One-click GitHub export to deploy your creation.',
  },
];

const recentApps = [
  {
    title: 'Budget Tracker Pro',
    description: 'Personal finance tracker with CSV import, expense categorization, and AI insights',
    author: 'alex_dev',
    forks: 234,
    gradient: 'from-blue-500 to-cyan-500',
  },
  {
    title: 'Habit Streak Builder',
    description: 'Build daily habits with streak tracking, PWA push notifications, and weekly reports',
    author: 'sarah_codes',
    forks: 189,
    gradient: 'from-green-500 to-emerald-500',
  },
  {
    title: 'Daily Planner AI',
    description: 'Smart daily planner with calendar sync, task prioritization, and focus timers',
    author: 'mike_builds',
    forks: 156,
    gradient: 'from-purple-500 to-pink-500',
  },
];

export default function HomePage() {
  const { data: session } = useSession();
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <div className="min-h-screen bg-background">
      {/* Navigation */}
      <nav className="sticky top-0 z-50 border-b bg-background/95 backdrop-blur supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto px-4">
          <div className="flex h-16 items-center justify-between">
            <div className="flex items-center gap-2">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                <Sparkles className="h-5 w-5" />
              </div>
              <span className="text-xl font-bold gradient-text">Life Forge AI</span>
            </div>

            {/* Desktop Nav */}
            <div className="hidden md:flex items-center gap-6">
              <Link href="/dashboard" className="text-sm font-medium hover:text-primary transition-colors">
                Dashboard
              </Link>
              <Link href="/gallery" className="text-sm font-medium hover:text-primary transition-colors">
                Gallery
              </Link>
              <Link href="/docs" className="text-sm font-medium hover:text-primary transition-colors">
                Docs
              </Link>
            </div>

            <div className="flex items-center gap-2">
              <ModeToggle />
              {session ? (
                <DropdownMenu>
                  <DropdownMenuTrigger asChild>
                    <Button variant="ghost" size="icon" className="relative h-9 w-9 rounded-full">
                      {session.user?.image ? (
                        <img
                          src={session.user.image}
                          alt={session.user.name || 'User'}
                          className="h-9 w-9 rounded-full"
                        />
                      ) : (
                        <div className="flex h-9 w-9 items-center justify-center rounded-full bg-primary text-primary-foreground">
                          {session.user?.name?.[0] || 'U'}
                        </div>
                      )}
                    </Button>
                  </DropdownMenuTrigger>
                  <DropdownMenuContent align="end">
                    <DropdownMenuItem asChild>
                      <Link href="/dashboard">Dashboard</Link>
                    </DropdownMenuItem>
                    <DropdownMenuItem asChild>
                      <Link href="/gallery">My Apps</Link>
                    </DropdownMenuItem>
                    <DropdownMenuItem onClick={() => signOut()}>Sign Out</DropdownMenuItem>
                  </DropdownMenuContent>
                </DropdownMenu>
              ) : (
                <Button onClick={() => signIn('github')} size="sm" className="gap-2">
                  <Github className="h-4 w-4" />
                  Sign In
                </Button>
              )}

              {/* Mobile menu button */}
              <Button
                variant="ghost"
                size="icon"
                className="md:hidden"
                onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              >
                {mobileMenuOpen ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
              </Button>
            </div>
          </div>

          {/* Mobile Nav */}
          {mobileMenuOpen && (
            <div className="md:hidden py-4 border-t animate-fade-in">
              <div className="flex flex-col gap-3">
                <Link
                  href="/dashboard"
                  className="text-sm font-medium hover:text-primary transition-colors"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  Dashboard
                </Link>
                <Link
                  href="/gallery"
                  className="text-sm font-medium hover:text-primary transition-colors"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  Gallery
                </Link>
                <Link
                  href="/docs"
                  className="text-sm font-medium hover:text-primary transition-colors"
                  onClick={() => setMobileMenuOpen(false)}
                >
                  Docs
                </Link>
              </div>
            </div>
          )}
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative overflow-hidden py-20 md:py-32">
        <div className="absolute inset-0 -z-10">
          <div className="absolute top-0 left-1/2 -translate-x-1/2 w-[800px] h-[800px] bg-primary/20 rounded-full blur-[120px]" />
          <div className="absolute bottom-0 right-0 w-[600px] h-[600px] bg-purple-500/10 rounded-full blur-[100px]" />
        </div>

        <div className="container mx-auto px-4">
          <div className="mx-auto max-w-4xl text-center">
            <Badge variant="secondary" className="mb-6 px-4 py-1 text-sm">
              🚀 Now in Public Beta — v1.0.0
            </Badge>
            <h1 className="text-4xl md:text-6xl lg:text-7xl font-bold tracking-tight mb-6">
              Forge Your{' '}
              <span className="gradient-text">Life Apps</span>
              <br />
              From Natural Language
            </h1>
            <p className="text-lg md:text-xl text-muted-foreground max-w-2xl mx-auto mb-10">
              Describe real-life needs — budget tracker, habit builder, daily planner — and get a
              full deployable personal application generated instantly.
            </p>
            <div className="flex flex-col sm:flex-row gap-4 justify-center">
              <Button size="lg" className="gap-2 h-12 px-8" asChild>
                <Link href="/dashboard">
                  Start Forging <ArrowRight className="h-4 w-4" />
                </Link>
              </Button>
              <Button size="lg" variant="outline" className="h-12 px-8" asChild>
                <Link href="/gallery">View Gallery</Link>
              </Button>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="py-20 bg-muted/30">
        <div className="container mx-auto px-4">
          <div className="text-center mb-16">
            <h2 className="text-3xl md:text-4xl font-bold mb-4">Built for Life Apps</h2>
            <p className="text-muted-foreground max-w-xl mx-auto">
              Everything you need to turn everyday needs into powerful, deployable applications
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-4 gap-6">
            {features.map((feature, i) => (
              <Card key={i} className="group hover:shadow-lg transition-all duration-300">
                <CardHeader>
                  <div className="mb-4 group-hover:scale-110 transition-transform duration-300">
                    {feature.icon}
                  </div>
                  <CardTitle className="text-lg">{feature.title}</CardTitle>
                </CardHeader>
                <CardContent>
                  <CardDescription>{feature.description}</CardDescription>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* Recent Apps */}
      <section className="py-20">
        <div className="container mx-auto px-4">
          <div className="flex items-center justify-between mb-12">
            <div>
              <h2 className="text-3xl md:text-4xl font-bold mb-2">Trending in Gallery</h2>
              <p className="text-muted-foreground">Popular apps forged by the community</p>
            </div>
            <Button variant="outline" asChild>
              <Link href="/gallery">View All</Link>
            </Button>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            {recentApps.map((app, i) => (
              <Card key={i} className="group overflow-hidden hover:shadow-xl transition-all duration-300">
                <div className={`h-32 bg-gradient-to-br ${app.gradient} relative`}>
                  <div className="absolute inset-0 flex items-center justify-center">
                    <div className="w-16 h-16 rounded-2xl bg-white/20 backdrop-blur flex items-center justify-center">
                      <Sparkles className="h-8 w-8 text-white" />
                    </div>
                  </div>
                </div>
                <CardHeader>
                  <CardTitle className="group-hover:text-primary transition-colors">
                    {app.title}
                  </CardTitle>
                  <CardDescription>{app.description}</CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-muted-foreground">by {app.author}</span>
                    <Badge variant="secondary">{app.forks} forks</Badge>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-20 bg-primary text-primary-foreground">
        <div className="container mx-auto px-4 text-center">
          <h2 className="text-3xl md:text-4xl font-bold mb-4">Ready to Forge?</h2>
          <p className="text-primary-foreground/80 max-w-xl mx-auto mb-8">
            Join thousands of users who've turned their everyday needs into powerful, personalized
            applications.
          </p>
          <Button size="lg" variant="secondary" className="h-12 px-8" asChild>
            <Link href="/dashboard">
              Start Forging Now <ArrowRight className="ml-2 h-4 w-4" />
            </Link>
          </Button>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 border-t">
        <div className="container mx-auto px-4">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-2">
              <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-primary text-primary-foreground">
                <Sparkles className="h-4 w-4" />
              </div>
              <span className="font-bold">Life Forge AI</span>
            </div>
            <p className="text-sm text-muted-foreground">
              Open Source MIT License — Built with ❤️ by the community
            </p>
            <div className="flex gap-4">
              <Link href="/privacy" className="text-sm text-muted-foreground hover:text-foreground">
                Privacy
              </Link>
              <Link href="/terms" className="text-sm text-muted-foreground hover:text-foreground">
                Terms
              </Link>
              <Link href="https://github.com" className="text-sm text-muted-foreground hover:text-foreground">
                GitHub
              </Link>
            </div>
          </div>
        </div>
      </footer>
    </div>
  );
}
