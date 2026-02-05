import React from 'react';
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { MapPin, Users, Calendar, Building2 } from "lucide-react";

interface StadiumCardProps {
  id: number;
  name: string;
  team: string;
  location: string;
  capacity: number;
  opened?: number;
  imageUrl?: string;
}

export const StadiumCard: React.FC<StadiumCardProps> = ({
  id,
  name,
  team,
  location,
  capacity,
  opened,
  imageUrl,
}) => {
  return (
    <Card className="w-full hover:shadow-2xl hover:scale-[1.02] transition-all duration-300 overflow-hidden group">
      {/* Stadium Image */}
      {imageUrl && (
        <div className="relative h-48 w-full overflow-hidden bg-muted">
          <img
            src={imageUrl}
            alt={name}
            className="w-full h-full object-cover group-hover:scale-110 transition-transform duration-500"
            onError={(e) => {
              e.currentTarget.src = 'https://via.placeholder.com/400x300?text=Stadium';
            }}
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/60 to-transparent" />
          <Badge 
            variant="secondary" 
            className="absolute top-3 right-3 bg-white/90 backdrop-blur-sm"
          >
            #{id}
          </Badge>
        </div>
      )}

      <CardHeader className="relative">
        <div className="absolute inset-0 bg-gradient-to-br from-primary/5 to-secondary/5 opacity-0 group-hover:opacity-100 transition-opacity duration-300" />
        
        <div className="relative z-10">
          <CardTitle className="text-xl mb-2 flex items-center gap-2 group-hover:text-primary transition-colors">
            <Building2 className="h-5 w-5" />
            {name}
          </CardTitle>
          <CardDescription className="text-base font-semibold text-primary">
            {team}
          </CardDescription>
        </div>
      </CardHeader>

      <CardContent className="space-y-3">
        {/* Location */}
        <div className="flex items-center justify-between p-2 rounded-md bg-muted/50 hover:bg-muted transition-colors">
          <div className="flex items-center gap-2">
            <MapPin className="h-4 w-4 text-blue-500" />
            <span className="text-sm font-medium">Location</span>
          </div>
          <span className="text-sm font-semibold">{location}</span>
        </div>

        {/* Capacity */}
        <div className="flex items-center justify-between p-2 rounded-md bg-muted/50 hover:bg-muted transition-colors">
          <div className="flex items-center gap-2">
            <Users className="h-4 w-4 text-green-500" />
            <span className="text-sm font-medium">Capacity</span>
          </div>
          <span className="text-sm font-bold text-green-500">
            {capacity.toLocaleString()}
          </span>
        </div>

        {/* Year Opened */}
        {opened && (
          <div className="flex items-center justify-between p-2 rounded-md bg-muted/50 hover:bg-muted transition-colors">
            <div className="flex items-center gap-2">
              <Calendar className="h-4 w-4 text-orange-500" />
              <span className="text-sm font-medium">Opened</span>
            </div>
            <span className="text-sm font-semibold">{opened}</span>
          </div>
        )}
      </CardContent>
    </Card>
  );
};

export default StadiumCard;
