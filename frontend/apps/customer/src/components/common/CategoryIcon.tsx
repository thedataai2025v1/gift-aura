import {
  IconBriefcase,
  IconCake,
  IconGift,
  IconHeart,
  IconPencil,
  IconRings,
  IconStar,
} from "@tabler/icons-react";

const ICON_MAP: Record<string, React.ComponentType<{ className?: string }>> = {
  "ti-cake": IconCake,
  "ti-heart": IconHeart,
  "ti-rings": IconRings,
  "ti-star": IconStar,
  "ti-pencil": IconPencil,
  "ti-briefcase": IconBriefcase,
};

export function CategoryIcon({ icon, className }: { icon: string; className?: string }) {
  const Component = ICON_MAP[icon] ?? IconGift;
  return <Component className={className} />;
}
