"use client";

import { useState, useEffect } from "react";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { AlertCircle, User, Users } from "lucide-react";

interface Player {
  id: number;
  name: string;
  team: string;
  position: string;
  height: string;
  weight: string;
}

const PlayersInfoPage = () => {
  const [players, setPlayers] = useState<Player[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    const fetchPlayers = async () => {
      setIsLoading(true);
      setError("");

      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080";
        const response = await fetch(`${apiUrl}/api/player-info`);

        if (!response.ok) {
          if (response.status === 404) {
            setError("No player data available");
          } else {
            setError(`Error ${response.status}: Failed to fetch players`);
          }
          setIsLoading(false);
          return;
        }

        const data = await response.json();
        setPlayers(data);
      } catch (err) {
        setError("Network error: Failed to connect to the server");
      } finally {
        setIsLoading(false);
      }
    };

    fetchPlayers();
  }, []);

  // Loading state
  if (isLoading) {
    return (
      <div className="p-6 max-w-7xl mx-auto">
        <div className="mb-6">
          <Skeleton className="h-10 w-64 mb-2" />
          <Skeleton className="h-4 w-96" />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <Card key={i} className="w-full">
              <CardHeader>
                <Skeleton className="h-6 w-3/4 mb-2" />
                <Skeleton className="h-4 w-1/2" />
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <Skeleton className="h-4 w-full" />
                  <Skeleton className="h-4 w-full" />
                  <Skeleton className="h-4 w-3/4" />
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      </div>
    );
  }

  // Error state
  if (error) {
    return (
      <div className="p-6 max-w-7xl mx-auto">
        <Alert variant="destructive">
          <AlertCircle className="h-4 w-4" />
          <AlertTitle>Error</AlertTitle>
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      </div>
    );
  }

  // Empty state
  if (players.length === 0) {
    return (
      <div className="p-6 max-w-7xl mx-auto">
        <Alert>
          <Users className="h-4 w-4" />
          <AlertTitle>No Players Found</AlertTitle>
          <AlertDescription>
            There are no players in the database yet.
          </AlertDescription>
        </Alert>
      </div>
    );
  }

  // Success state - display players
  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2 flex items-center gap-2">
          <Users className="h-8 w-8" />
          NBA Players Information
        </h1>
        <p className="text-muted-foreground text-lg">
          Displaying {players.length} player{players.length !== 1 ? "s" : ""} from the database
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {players.map((player) => (
          <Card
            key={player.id}
            className="w-full hover:shadow-lg transition-shadow duration-200"
          >
            <CardHeader>
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <CardTitle className="text-xl mb-2 flex items-center gap-2">
                    <User className="h-5 w-5" />
                    {player.name}
                  </CardTitle>
                  <CardDescription className="text-base">
                    {player.team}
                  </CardDescription>
                </div>
                <Badge variant="secondary" className="ml-2">
                  #{player.id}
                </Badge>
              </div>
            </CardHeader>
            <CardContent>
              <div className="space-y-3">
                <div className="flex items-center justify-between border-b pb-2">
                  <span className="text-sm font-medium text-muted-foreground">
                    Position:
                  </span>
                  <Badge variant="outline">{player.position}</Badge>
                </div>
                <div className="flex items-center justify-between border-b pb-2">
                  <span className="text-sm font-medium text-muted-foreground">
                    Height:
                  </span>
                  <span className="text-sm font-semibold">{player.height}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-sm font-medium text-muted-foreground">
                    Weight:
                  </span>
                  <span className="text-sm font-semibold">{player.weight}</span>
                </div>
              </div>
            </CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
};

export default PlayersInfoPage;
