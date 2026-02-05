import { cn } from "@/lib/utils";
import { Building2, SettingsIcon, UsersIcon } from "lucide-react";
import Link from "next/link";
import { GoHome, GoHomeFill } from "react-icons/go";

import { CiBasketball } from "react-icons/ci";
import { FaBasketball, FaWarehouse } from "react-icons/fa6";
import { SiGithubcopilot } from "react-icons/si";
import { MdOutlineSportsHandball } from "react-icons/md";

const routes = [
  {
    label: "Home",
    href: "/",
    icon: GoHome,
    activeIcon: GoHomeFill,
  },
  {
    label: "NBA Scores",
    href: "/nba-scores",
    icon: CiBasketball,
    activeIcon: FaBasketball,
  },
  {
    label: "Stadiums",
    href: "/stadiums",
    icon: Building2,
    activeIcon: Building2,
  },
  {
    label: "Optimization",
    href: "/optimization",
    icon: SiGithubcopilot,
    activeIcon: SiGithubcopilot,
  },
  {
    label: "Players Info",
    href: "/players-info",
    icon: UsersIcon,
    activeIcon: UsersIcon,
  },
  {
    label: "Add Player",
    href: "/add-player",
    icon: SettingsIcon,
    activeIcon: SettingsIcon,
  },
];

export const Navigation = () => {
  return (
    <ul className="flex flex-col">
      {routes.map((item) => {
        const isActive = false;
        const Icon = isActive ? item.activeIcon : item.icon;

        return (
          <Link key={item.href} href={item.href}>
            <div
              className={cn(
                "flex items-center gap-2.5 p-2.5 rounded-md font-medium hover:text-primary transition text-neutral-500",
                isActive && "bg-white shadow-sm hover:opacity-100 text-primary"
              )}
            >
              <Icon className="size-5 text-neutral-500" />
              {item.label}
            </div>
          </Link>
        );
      })}
    </ul>
  );
};
