'use client';

import { useState, useEffect } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { Flame, Brain, Target, Play } from 'lucide-react';
import { Slider } from '@/components/ui/slider';

export default function Dashboard() {
  const [plasticity, setPlasticity] = useState(78); // 0-100
  const [crystallizedMastery, setCrystallizedMastery] = useState(82);
  const [proceduralMastery, setProceduralMastery] = useState(67);
  const [streak, setStreak] = useState(7);
  const [flowDays, setFlowDays] = useState(4);

  // Simulate live plasticity updates (in real app this comes from backend)
  useEffect(() => {
    const interval = setInterval(() => {
      setPlasticity(prev => Math.min(100, Math.max(40, prev + (Math.random() - 0.5) * 3)));
    }, 4000);
    return () => clearInterval(interval);
  }, []);

  const getPlasticityColor = (value: number) => {
    if (value >= 85) return 'text-emerald-500';
    if (value >= 65) return 'text-amber-500';
    return 'text-rose-500';
  };

  const startSession = () => {
    alert("🚀 Starting next neuro-optimized session...\n\nTrajectory engine would call your FastAPI here.");
    // TODO: Call your backend /api/next-prompt
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-white p-6">
      <div className="max-w-5xl mx-auto">
        <div className="flex justify-between items-center mb-10">
          <div>
            <h1 className="text-4xl font-bold flex items-center gap-3">
              <Brain className="w-10 h-10 text-violet-500" />
              Neocortex
            </h1>
            <p className="text-zinc-400 mt-1">Your brain's external long-term memory</p>
          </div>
          <Button onClick={startSession} size="lg" className="bg-violet-600 hover:bg-violet-700">
            <Play className="mr-2 h-5 w-5" />
            Start Next Session
          </Button>
          <Button onClick={() => window.location.href = '/session' } className="bg-violet-600 hover:bg-violet-700"
            variant="outline"
            size="lg"
          >
            Skip to Session (Demo)
          </Button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* Plasticity Gauge - The Star of the Dashboard */}
          <Card className="lg:col-span-5 bg-zinc-900 border-zinc-800">
            <CardHeader>
              <CardTitle className="flex items-center gap-2">
                <Target className="h-5 w-5" />
                Brain Plasticity Gauge
              </CardTitle>
              <p className="text-sm text-zinc-400">How ready your brain is for new learning right now</p>
            </CardHeader>
            <CardContent className="flex flex-col items-center justify-center py-12">
              <div className={`text-8xl font-bold mb-2 ${getPlasticityColor(plasticity)}`}>
                {plasticity}
              </div>
              <div className="text-xl text-zinc-400 mb-8">/ 100</div>
              
              <Progress value={plasticity} className="w-64 h-3 mb-6" />
              
              <div className="text-center">
                <Badge variant={plasticity > 80 ? "default" : "secondary"} className="text-sm">
                  {plasticity > 85 ? "🔥 High Plasticity Window" : 
                   plasticity > 65 ? "Good Learning State" : "Recharge Recommended"}
                </Badge>
              </div>
            </CardContent>
          </Card>

          {/* Mastery Overview */}
          <div className="lg:col-span-7 space-y-6">
            <Card className="bg-zinc-900 border-zinc-800">
              <CardHeader>
                <CardTitle>Mastery Overview</CardTitle>
              </CardHeader>
              <CardContent className="space-y-8">
                {/* Crystallized */}
                <div>
                  <div className="flex justify-between mb-2">
                    <span className="text-sm font-medium">Crystallized Knowledge (Schemas)</span>
                    <span className="text-sm text-emerald-400">{crystallizedMastery}%</span>
                  </div>
                  <Progress value={crystallizedMastery} className="h-3" />
                  <p className="text-xs text-zinc-500 mt-1">Deep understanding • Flexible recall</p>
                </div>

                {/* Procedural */}
                <div>
                  <div className="flex justify-between mb-2">
                    <span className="text-sm font-medium">Procedural Skills (Automaticity)</span>
                    <span className="text-sm text-violet-400">{proceduralMastery}%</span>
                  </div>
                  <Progress value={proceduralMastery} className="h-3" />
                  <p className="text-xs text-zinc-500 mt-1">Flow state • Real-world fluency</p>
                </div>
              </CardContent>
            </Card>

            {/* Streaks */}
            <div className="grid grid-cols-2 gap-6">
              <Card className="bg-zinc-900 border-zinc-800">
                <CardContent className="pt-6">
                  <div className="flex items-center gap-4">
                    <Flame className="h-10 w-10 text-orange-500" />
                    <div>
                      <div className="text-4xl font-bold">{streak}</div>
                      <div className="text-sm text-zinc-400">Day Streak</div>
                    </div>
                  </div>
                </CardContent>
              </Card>

              <Card className="bg-zinc-900 border-zinc-800">
                <CardContent className="pt-6">
                  <div className="flex items-center gap-4">
                    <Brain className="h-10 w-10 text-sky-500" />
                    <div>
                      <div className="text-4xl font-bold">{flowDays}</div>
                      <div className="text-sm text-zinc-400">Flow Days</div>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}