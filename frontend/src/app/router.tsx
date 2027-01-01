import { createBrowserRouter } from 'react-router-dom'
import { PublicLayout } from '../layouts/PublicLayout'
import { Home } from '../pages/Home'
import { Categories, Category } from '../pages/Categories'
import { GuidePage } from '../features/Guide'
import { NotFound } from '../components/Page'

export const router = createBrowserRouter([
  {
    path: '/',
    Component: PublicLayout,
    errorElement: (
      <main className="wrap section">
        <h1>Page unavailable</h1>
        <p>Check your connection and try again.</p>
        <a href="/">Reload home</a>
      </main>
    ),
    children: [
      ...[
        'login',
        'register',
        'verify-email',
        'forgot-password',
        'reset-password',
      ].map((path) => ({ path, lazy: () => import('../pages/Auth') })),
      ...['dashboard', 'admin'].map((path) => ({
        path,
        lazy: () => import('../pages/Workspace'),
      })),
      { index: true, Component: Home },
      { path: 'categories', Component: Categories },
      { path: 'categories/:category', Component: Category },
      { path: 'guide/:category?', Component: GuidePage },
      { path: 'about', lazy: () => import('../pages/About') },
      { path: 'explore', lazy: () => import('../pages/Explore') },
      { path: 'how-it-works', lazy: () => import('../pages/Process') },
      { path: 'report', lazy: () => import('../pages/Report') },
      { path: 'contact', lazy: () => import('../pages/Contact') },
      { path: 'help', lazy: () => import('../pages/Help') },
      {
        path: 'privacy',
        lazy: async () => ({
          Component: (await import('../pages/Policies')).Privacy,
        }),
      },
      {
        path: 'terms',
        lazy: async () => ({
          Component: (await import('../pages/Policies')).Terms,
        }),
      },
      { path: '*', Component: NotFound },
    ],
  },
])
