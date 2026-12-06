'use client';

import { useState } from 'react';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Badge } from '@/components/ui/badge';
import { ArrowLeft, Brain, Play } from 'lucide-react';

export default function LearningSession() {
  const [llmContent, setLlmContent] = useState<string>("");
  const [prompt, setPrompt] = useState<string>("");
  const [userResponse, setUserResponse] = useState<string>("");
  const [hasQuestion, setHasQuestion] = useState(false);

  const generateQuestion = () => {
    setLlmContent(`The For-Loop Iteration Principle is one of the most fundamental and reliable patterns in programming. It allows us to repeat a block of code a known number of times with clear bounds. 

Formally, a for-loop consists of three parts: initialization, condition, and increment/decrement. This structure makes the loop predictable and easy to reason about, which is why it is heavily used when the number of iterations is known in advance.

Real-world analogies help solidify this concept:
• Walking up a flight of stairs — you know exactly how many steps there are.
• A washing machine running for a fixed number of minutes.
• Reading pages in a book chapter — you know the total number of pages.

In contrast, a While loop is used when the termination condition is not known upfront. Understanding this distinction helps build strong mental models for choosing the right iteration tool.

Common edge cases include empty collections, single-item collections, and extremely large collections that may cause performance concerns. Mastery of this principle is a key stepping stone toward writing clean, efficient, and maintainable code.`);

    setPrompt(`Explain the For-Loop Iteration Principle in detail. Start with a precise definition, then provide at least three real-world analogies (one from everyday life, one from nature, and one from software engineering). Show how it connects to While loops as a related but distinct concept. Discuss the performance implications, common edge cases, and when you would choose a for-loop over other iteration methods. Finally, suggest two practical variation exercises for deliberate practice.`);

    setHasQuestion(true);
    setUserResponse("");
  };

  const resetSession = () => {
    setLlmContent("");
    setPrompt("");
    setHasQuestion(false);
    setUserResponse("");
  };

  const handleDontKnow = () => {
    alert("Don't know selected — trajectory engine would now give a hint or easier prompt.");
  };

  return (
    <div className="min-h-screen bg-zinc-950 text-white p-6">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="flex items-center justify-between mb-8">
          <Button variant="ghost" onClick={() => window.history.back()}>
            <ArrowLeft className="mr-2 h-5 w-5" /> Back to Dashboard
          </Button>
          <h1 className="text-3xl font-bold flex items-center gap-3">
            <Brain className="h-8 w-8 text-violet-500" />
            Learning Session
          </h1>
          <Badge variant="outline">Plasticity: 81%</Badge>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
          {/* LEFT SIDEBAR */}
          <div className="lg:col-span-3 space-y-6">
            <Card className="bg-zinc-900 border border-zinc-800 h-[280px] flex flex-col">
              <CardHeader>
                <CardTitle>Knowledge Graph</CardTitle>
              </CardHeader>
              <CardContent className="flex-1 flex flex-col justify-end p-6">
                <Button
                  onClick={generateQuestion}
                  className="w-full bg-violet-600 hover:bg-violet-700 text-white"
                >
                  <Play className="mr-2 h-4 w-4" />
                  Test Question Generation
                </Button>
              </CardContent>
            </Card>

            <Card className="bg-zinc-900 border border-zinc-800 h-[360px]">
              <CardHeader>
                <CardTitle>Thinking</CardTitle>
              </CardHeader>
              <CardContent className="space-y-4 pt-2 px-6">
                <div className="bg-zinc-950 border border-zinc-700 rounded-xl p-4 text-sm h-28">
                  Top section: Formatted thinking / notes area
                </div>
                <div className="bg-zinc-950 border border-zinc-700 rounded-xl p-3 text-sm h-12">
                  Bottom section: Additional content
                </div>
              </CardContent>
            </Card>
          </div>

          {/* MAIN CONTENT AREA */}
          <div className="lg:col-span-9">
            <Card className="bg-zinc-900 border border-zinc-800 h-[620px] flex flex-col">
              <CardContent className="flex-1 flex flex-col p-6 overflow-hidden">
                {/* LLM Content Area */}
                <div className="flex-1 overflow-y-auto scrollbar-hide text-base leading-relaxed prose prose-invert pr-4">
                  {!llmContent ? (
                    <div className="flex flex-col items-center justify-center h-full text-center text-zinc-400">
                      <Brain className="h-16 w-16 mb-6 text-zinc-700" />
                      <p className="text-xl">Ready for your next neuro-optimized step?</p>
                      <p className="text-sm mt-3">Click the button in the sidebar to generate a prompt</p>
                    </div>
                  ) : (
                    <div className="whitespace-pre-wrap">
                      {llmContent}
                    </div>
                  )}
                </div>

                {/* Question + Response Area */}
                {hasQuestion && (
                  <div className="border-t border-zinc-700 mt-6 pt-6 flex flex-col">
                    <div className="bg-zinc-950 border border-zinc-700 rounded-2xl p-6 text-base leading-relaxed mb-6">
                      {prompt}
                    </div>

                    <div className="flex gap-3 items-end">
                      <div className="flex-1">
                        <label className="text-sm text-zinc-400 mb-2 block">Your Response</label>
                        <Textarea
                          value={userResponse}
                          onChange={(e) => setUserResponse(e.target.value)}
                          placeholder="Write your detailed response here..."
                          className="min-h-[120px] bg-zinc-950 border-zinc-700 text-base resize-y focus-visible:ring-violet-500"
                        />
                      </div>

                      <Button
                        onClick={handleDontKnow}
                        variant="outline"
                        className="h-12 px-8 whitespace-nowrap border-zinc-700 hover:bg-zinc-800"
                      >
                        Don't know
                      </Button>
                    </div>
                  </div>
                )}
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  );
}

function handleDontKnow() {
  alert("Don't know selected — trajectory engine would now give a hint or easier prompt.");
}