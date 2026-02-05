"use client";

import { useState, useEffect } from "react";
import StadiumCard from "@/components/StadiumCard";
import { Skeleton } from "@/components/ui/skeleton";
import { Alert, AlertDescription, AlertTitle } from "@/components/ui/alert";
import { AlertCircle, Building2 } from "lucide-react";

interface Stadium {
  id: number;
  name: string;
  team: string;
  location: string;
  capacity: number;
  opened?: number;
  imageUrl?: string;
}

interface StadiumsResponse {
  stadiums: Stadium[];
}

const StadiumsPage = () => {
  const [stadiums, setStadiums] = useState<Stadium[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string>("");

  useEffect(() => {
    const fetchStadiums = async () => {
      setIsLoading(true);
      setError("");

      try {
        const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8080";
        const response = await fetch(`${apiUrl}/api/stadiums`);

        if (!response.ok) {
          if (response.status === 404) {
            setError("No stadium data available");
          } else {
            setError(`Error ${response.status}: Failed to fetch stadiums`);
          }
          setIsLoading(false);
          return;
        }

        const data: StadiumsResponse = await response.json();
        setStadiums(data.stadiums || []);
      } catch (err) {
        setError("Network error: Failed to connect to the server");
      } finally {
        setIsLoading(false);
      }
    };

    fetchStadiums();
  }, []);

  // Loading state with skeleton cards
  if (isLoading) {
    return (
      <div className="p-6 max-w-7xl mx-auto">
        <div className="mb-6">
          <Skeleton className="h-10 w-64 mb-2" />
          <Skeleton className="h-4 w-96" />
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {[1, 2, 3, 4, 5, 6].map((i) => (
            <div key={i} className="w-full">
              <Skeleton className="h-48 w-full mb-4" />
              <Skeleton className="h-6 w-3/4 mb-2" />
              <Skeleton className="h-4 w-1/2 mb-4" />
              <div className="space-y-2">
                <Skeleton className="h-10 w-full" />
                <Skeleton className="h-10 w-full" />
                <Skeleton className="h-10 w-full" />
              </div>
            </div>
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
  if (stadiums.length === 0) {
    return (
      <div className="p-6 max-w-7xl mx-auto">
        <Alert>
          <Building2 className="h-4 w-4" />
          <AlertTitle>No Stadiums Found</AlertTitle>
          <AlertDescription>
            There are no stadiums in the database yet.
          </AlertDescription>
        </Alert>
      </div>
    );
  }

  // Success state - display stadiums
  return (
    <div className="p-6 max-w-7xl mx-auto">
      <div className="mb-8">
        <h1 className="text-4xl font-bold mb-2 flex items-center gap-2">
          <Building2 className="h-8 w-8" />
          NBA Stadiums
        </h1>
        <p className="text-muted-foreground text-lg">
          Explore {stadiums.length} iconic NBA arena{stadiums.length !== 1 ? "s" : ""} across the country
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {stadiums.map((stadium) => (
          <StadiumCard
            key={stadium.id}
            id={stadium.id}
            name={stadium.name}
            team={stadium.team}
            location={stadium.location}
            capacity={stadium.capacity}
            opened={stadium.opened}
            imageUrl={stadium.imageUrl}
          />
        ))}
      </div>
    </div>
  );
};

export default StadiumsPage;
