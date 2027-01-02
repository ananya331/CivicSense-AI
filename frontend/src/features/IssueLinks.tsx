import { useLocale } from '../app/locale'
import { Link } from 'react-router-dom'
import {
  ArrowRight,
  CircleDotDashed,
  Lightbulb,
  Route,
  Trash2,
  Waves,
  Shapes,
  type LucideIcon,
} from 'lucide-react'
import { ids, issues, type IssueId } from './issues'

export const icons: Record<IssueId, LucideIcon> = {
  pothole: CircleDotDashed,
  road_damage: Route,
  garbage: Trash2,
  drainage: Waves,
  streetlight: Lightbulb,
  other: Shapes,
}
export const clues: Record<IssueId, [string, string]> = {
  pothole: [
    'A hole or cavity in the road surface',
    'If the surface is cracked but no material is missing, choose road damage.',
  ],
  road_damage: [
    'Cracks, broken edges or uneven paving',
    'For a distinct hole in the road surface, choose potholes.',
  ],
  garbage: [
    'Uncollected waste or an overflowing bin',
    'If the main problem is a blocked water outlet, choose drainage.',
  ],
  drainage: [
    'Standing water, an overflowing drain or a blocked inlet',
    'Describe what you can see. A flooded lane alone does not identify the cause.',
  ],
  streetlight: [
    'A dark stretch of road or a faulty public light',
    'Distinguish a single faulty lamp from several dark lamps along a street.',
  ],
  other: [
    'A public infrastructure issue outside these categories',
    'Use a specific category when possible. Leave out private disputes and personal information.',
  ],
}
export function IssueLinks({ directory = false }: { directory?: boolean }) {
  const { t } = useLocale()

  return (
    <div className={directory ? 'directory' : 'categories'}>
      {ids.map((id) => {
        const Icon = icons[id]
        return (
          <Link key={id} to={'/categories/' + id}>
            <Icon />
            <span>
              {t(issues[id].name)}
              {directory && <small>{t(clues[id][0])}</small>}
            </span>
            <ArrowRight size={17} />
          </Link>
        )
      })}
    </div>
  )
}
