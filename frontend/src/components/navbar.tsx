"use client";

import { MobileSidebar } from "./mobile-sidebar";
import { useAuth } from "@/contexts/AuthContext";
import { Button } from "./ui/button";
import { LogOut, User } from "lucide-react";
import ThemeToggle from "./ThemeToggle";

export const Navbar = () => {
  const { user, logout } = useAuth();

  return (
    <nav className="pt-4 px-6 flex items-center justify-between">
      <div className="flex-col hidden lg:flex">
        <h1 className="text-2xl font-semibold">
          Sport App GitHub Copilot Workshop
        </h1>
        <p className="text-muted-foreground">
          Elevate Your Game with Contoso Sport: Where Sports Passion Meets
          Performance!
        </p>
      </div>
      <MobileSidebar />

      <div className="flex items-center gap-4">
        <ThemeToggle />

        {user && (
          <div className="flex items-center gap-4">
            <div className="hidden md:flex items-center gap-2 text-sm">
              <User className="h-4 w-4" />
              <span className="font-medium">{user.name}</span>
              <span className="text-muted-foreground">({user.email})</span>
            </div>
            <Button
              variant="outline"
              size="sm"
              onClick={logout}
              className="flex items-center gap-2"
            >
              <LogOut className="h-4 w-4" />
              <span className="hidden sm:inline">Logout</span>
            </Button>
          </div>
        )}
      </div>
    </nav>
  );
};
