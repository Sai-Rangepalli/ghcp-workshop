import React, { useState } from 'react';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { User, TrendingUp, Activity, Target } from "lucide-react";

interface PlayerStats {
  pointsPerGame: number;
  assistsPerGame: number;
  reboundsPerGame: number;
}

interface PlayerCardProps {
  id: number;
  name: string;
  team: string;
  position: string;
  height?: string;
  weight?: string;
  stats?: PlayerStats;
  showStats?: boolean;
}

export const PlayerCard: React.FC<PlayerCardProps> = ({
  id,
  name,
  team,
  position,
  height = 'N/A',
  weight = 'N/A',
  stats = {
    pointsPerGame: 0,
    assistsPerGame: 0,
    reboundsPerGame: 0
  },
  showStats = true,
}) => {
  const [isHovered, setIsHovered] = useState(false);

  return (
    <Card 
      className="w-full hover:shadow-2xl hover:scale-105 hover:border-primary/50 transition-all duration-300 cursor-pointer group"
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      <CardHeader className="relative overflow-hidden">
        {/* Animated background effect on hover */}
        <div className={`absolute inset-0 bg-gradient-to-br from-primary/5 to-secondary/5 transition-opacity duration-300 ${isHovered ? 'opacity-100' : 'opacity-0'}`} />
        
        <div className="flex items-start justify-between relative z-10">
          <div className="flex-1">
            <CardTitle className={`text-xl mb-2 flex items-center gap-2 transition-colors duration-200 ${isHovered ? 'text-primary' : ''}`}>
              <User className={`h-5 w-5 transition-transform duration-300 ${isHovered ? 'scale-110 rotate-12' : ''}`} />
              {name}
            </CardTitle>
            <CardDescription className="text-base font-medium">
              {team}
            </CardDescription>
          </div>
          <Badge 
            variant="secondary" 
            className={`ml-2 transition-all duration-300 ${isHovered ? 'scale-110 bg-primary text-primary-foreground' : ''}`}
          >
            #{id}
          </Badge>
        </div>
      </CardHeader>
      
      <CardContent className="space-y-4">
        {/* Player Info Section */}
        <div className="space-y-3">
          <div className="flex items-center justify-between border-b pb-2 group-hover:border-primary/30 transition-colors">
            <span className="text-sm font-medium text-muted-foreground">
              Position:
            </span>
            <Badge variant="outline" className={`transition-colors duration-200 ${isHovered ? 'border-primary text-primary' : ''}`}>
              {position}
            </Badge>
          </div>
          <div className="flex items-center justify-between border-b pb-2 group-hover:border-primary/30 transition-colors">
            <span className="text-sm font-medium text-muted-foreground">
              Height:
            </span>
            <span className="text-sm font-semibold">{height}</span>
          </div>
          <div className="flex items-center justify-between pb-2">
            <span className="text-sm font-medium text-muted-foreground">
              Weight:
            </span>
            <span className="text-sm font-semibold">{weight}</span>
          </div>
        </div>

        {/* Player Statistics Section */}
        {showStats && (
          <div className={`space-y-2 pt-3 border-t transition-all duration-300 ${isHovered ? 'border-primary/30' : ''}`}>
            <div className="flex items-center gap-1 mb-3">
              <Activity className="h-4 w-4 text-primary" />
              <span className="text-sm font-semibold text-primary">Season Stats</span>
            </div>
            
            {/* Points Per Game */}
            <div className="flex items-center justify-between p-2 rounded-md bg-muted/50 hover:bg-muted transition-colors">
              <div className="flex items-center gap-2">
                <Target className="h-4 w-4 text-orange-500" />
                <span className="text-sm font-medium">PPG</span>
              </div>
              <span className="text-sm font-bold text-orange-500">
                {stats.pointsPerGame.toFixed(1)}
              </span>
            </div>

            {/* Assists Per Game */}
            <div className="flex items-center justify-between p-2 rounded-md bg-muted/50 hover:bg-muted transition-colors">
              <div className="flex items-center gap-2">
                <TrendingUp className="h-4 w-4 text-blue-500" />
                <span className="text-sm font-medium">APG</span>
              </div>
              <span className="text-sm font-bold text-blue-500">
                {stats.assistsPerGame.toFixed(1)}
              </span>
            </div>

            {/* Rebounds Per Game */}
            <div className="flex items-center justify-between p-2 rounded-md bg-muted/50 hover:bg-muted transition-colors">
              <div className="flex items-center gap-2">
                <Activity className="h-4 w-4 text-green-500" />
                <span className="text-sm font-medium">RPG</span>
              </div>
              <span className="text-sm font-bold text-green-500">
                {stats.reboundsPerGame.toFixed(1)}
              </span>
            </div>
          </div>
        )}

        {/* Hover indicator */}
        <div className={`text-center text-xs text-muted-foreground transition-opacity duration-300 ${isHovered ? 'opacity-100' : 'opacity-0'}`}>
          Click for more details
        </div>
      </CardContent>
    </Card>
  );
};

export default PlayerCard;
