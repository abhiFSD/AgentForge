'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { useAuth } from '@/lib/auth-context';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { Label } from '@/components/ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select';
import { Card } from '@/components/ui/card';
import { Bot } from 'lucide-react';
import { useToast } from '@/hooks/use-toast';
import apiClient from '@/lib/api/client';

export default function WelcomePage() {
  const router = useRouter();
  const { user } = useAuth();
  const { toast } = useToast();
  const [name, setName] = useState(user?.name || '');
  const [language, setLanguage] = useState('en');
  const [loading, setLoading] = useState(false);

  const handleContinue = async () => {
    setLoading(true);
    try {
      // Update user profile via backend API
      await apiClient.patch('/api/v1/users/me', {
        name,
        language,
      });

      toast({
        title: 'Success',
        description: 'Profile updated successfully',
      });

      router.push('/onboarding/workspace');
    } catch (error) {
      console.error('Failed to update profile:', error);
      toast({
        title: 'Error',
        description: 'Failed to update profile',
        variant: 'destructive',
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-gradient-to-b from-primary-50 to-white">
      <div className="w-full max-w-md px-4">
        <Card className="p-8">
          <div className="flex justify-center mb-6">
            <Bot className="h-16 w-16 text-primary-500" />
          </div>
          
          <h1 className="text-2xl font-bold text-center mb-2">
            Welcome to AgentForge!
          </h1>
          <p className="text-center text-gray-600 mb-8">
            Let's get you set up in just a few steps
          </p>

          <div className="space-y-4">
            <div>
              <Label htmlFor="name">Your Name</Label>
              <Input
                id="name"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Enter your name"
              />
            </div>

            <div>
              <Label htmlFor="language">Preferred Language</Label>
              <Select value={language} onValueChange={setLanguage}>
                <SelectTrigger>
                  <SelectValue placeholder="Select language" />
                </SelectTrigger>
                <SelectContent>
                  <SelectItem value="en">English</SelectItem>
                  <SelectItem value="hi">हिंदी (Hindi)</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <Button
              onClick={handleContinue}
              disabled={!name || loading}
              className="w-full"
              size="lg"
            >
              {loading ? 'Saving...' : 'Continue'}
            </Button>
          </div>

          <div className="mt-6 flex items-center justify-center gap-2">
            <div className="h-2 w-2 rounded-full bg-primary-500" />
            <div className="h-2 w-2 rounded-full bg-gray-300" />
            <div className="h-2 w-2 rounded-full bg-gray-300" />
          </div>
        </Card>
      </div>
    </div>
  );
}
