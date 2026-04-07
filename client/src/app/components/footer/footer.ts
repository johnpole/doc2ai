import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-footer',
  standalone: true,
  imports: [CommonModule],
  template: `
    <footer class="footer mt-auto">
      <div class="footer-stats flex justify-center gap-8 mb-6">
        <div class="stat-item flex items-center gap-2">
          <svg class="stat-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <rect x="3" y="11" width="18" height="11" rx="2" ry="2"></rect>
            <path d="M7 11V7a5 5 0 0 1 10 0v4"></path>
          </svg>
          <span>End-to-End Local</span>
        </div>
        <div class="stat-item flex items-center gap-2">
          <svg class="stat-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <polyline points="22 12 18 12 15 21 9 3 6 12 2 12"></polyline>
          </svg>
          <span>OCR + Transcript Ready</span>
        </div>
        <div class="stat-item flex items-center gap-2">
          <svg class="stat-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
            <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"></path>
          </svg>
          <span>No Cloud Tracking</span>
        </div>
      </div>
      <div class="branding flex flex-col items-center">
        <p class="author">
          Convert once, reuse everywhere.
        </p>
        <p class="tech-stack text-sm">Use the local UI or call the Python utility directly from your CLI workflow.</p>
      </div>
    </footer>
  `,
  styles: [`
    .footer {
      padding-top: 4rem;
      border-top: 1px solid rgba(20, 20, 19, 0.05);
      padding-bottom: 3rem;
    }

    .stat-item {
      color: var(--text-secondary);
      font-size: 0.85rem;
      font-weight: 600;
    }

    .stat-icon {
      width: 16px;
      height: 16px;
      color: var(--accent-color);
      opacity: 0.8;
    }

    .branding {
      gap: 0.5rem;
    }

    .author {
      font-size: 0.95rem;
      font-weight: 600;
      color: var(--text-primary);
    }

    .accent-text {
      color: var(--accent-color);
      font-weight: 800;
      letter-spacing: 0.02em;
    }

    .tech-stack {
      color: var(--text-secondary);
      opacity: 0.7;
      font-weight: 400;
    }
  `]
})
export class FooterComponent {}
