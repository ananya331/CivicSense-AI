export interface Issue {
  name: string
  hint: string
}

export const issues = {
  pothole: {
    name: 'Potholes',
    hint: 'Describe the hole’s approximate size and which side of the road it affects. Stay out of traffic.',
  },
  road_damage: {
    name: 'Road damage',
    hint: 'Describe the damaged surface and where the affected stretch starts and ends.',
  },
  garbage: {
    name: 'Garbage',
    hint: 'Note the type of waste, how long it has been there and whether it blocks access.',
  },
  drainage: {
    name: 'Drainage',
    hint: 'Mention standing water or a blocked drain and whether the problem follows rain.',
  },
  streetlight: {
    name: 'Streetlights',
    hint: 'Note which light is out and a nearby landmark. Keep away from exposed wiring.',
  },
  other: {
    name: 'Other issues',
    hint: 'Explain the public infrastructure problem, who it affects and when you noticed it.',
  },
} satisfies Record<string, Issue>

export type IssueId = keyof typeof issues
export const ids = Object.keys(issues) as IssueId[]

export function isIssue(value: string | undefined): value is IssueId {
  return value !== undefined && Object.hasOwn(issues, value)
}
