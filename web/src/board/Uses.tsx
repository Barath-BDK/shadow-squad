import { TabLink } from '@/sections/Hero'

// One row of chips naming the Big Data methods behind the view it sits in. The label links to the Course topics tab.
export function Uses({ items, className = '' }: { items: string[]; className?: string }) {
  return (
    <div className={`flex flex-wrap items-center gap-1.5 font-mono text-[14px] ${className}`}>
      <TabLink to="topics" className="mr-1 text-mute underline-offset-4 transition-colors hover:text-chalk hover:underline">Big Data used →</TabLink>
      {items.map((t) => <span key={t} className="rounded-sm border border-signal/25 bg-signal/[.07] px-2 py-0.5 text-signal">{t}</span>)}
    </div>
  )
}
