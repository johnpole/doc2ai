import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-header',
  standalone: true,
  imports: [CommonModule],
  template: `
    <header class="header flex flex-col items-center">
      <div class="badge animate-fade-in">
        <span class="status-pulse"></span>
        100% Local Intelligence
      </div>
      @if (backendVersion) {
        <div class="backend-chip animate-fade-in" [class.backend-chip-stale]="backendStale">
          <span class="backend-chip-label">Backend</span>
          <span>{{ backendVersion }}</span>
          @if (backendStartedAt) {
            <span class="backend-chip-separator">•</span>
            <span>{{ backendStartedAt }}</span>
          }
        </div>
      }
      <div class="logo-container animate-fade-in">
        <svg class="logo-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round">
          <circle cx="12" cy="12" r="10"></circle>
          <path d="M12 12m-4 0a4 4 0 1 0 8 0a4 4 0 1 0 -8 0"></path>
          <path d="M12 12l0 0"></path>
        </svg>
        <h1>{{ title }}</h1>
      </div>
      <p class="subtitle animate-fade-in">{{ subtitle }}</p>
    </header>
  `,
  styles: [`
    .header {
      text-align: center;
      margin-bottom: 4.5rem;
    }

    .badge {
      display: inline-flex;
      align-items: center;
      gap: 0.5rem;
      padding: 0.4rem 1.25rem;
      background: #F4F3EE;
      border: 1px solid rgba(20, 20, 19, 0.08);
      border-radius: 100px;
      color: var(--accent-color);
      font-size: 0.75rem;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 1.5rem;
    }

    .backend-chip {
      display: inline-flex;
      align-items: center;
      gap: 0.45rem;
      padding: 0.45rem 0.9rem;
      margin-bottom: 1.5rem;
      border-radius: 999px;
      background: rgba(255, 255, 255, 0.7);
      border: 1px solid rgba(20, 20, 19, 0.08);
      color: var(--text-secondary);
      font-size: 0.82rem;
      font-weight: 600;
      box-shadow: 0 8px 20px rgba(20, 20, 19, 0.04);
    }

    .backend-chip-stale {
      border-color: rgba(196, 88, 43, 0.28);
      color: #9a4d2f;
    }

    .backend-chip-label {
      color: var(--text-primary);
      font-weight: 700;
    }

    .backend-chip-separator {
      opacity: 0.5;
    }

    .status-pulse {
      width: 6px;
      height: 6px;
      background: var(--accent-color);
      border-radius: 100px;
      animation: pulse 2s infinite;
    }

    .logo-container {
      display: flex;
      align-items: center;
      gap: 1.25rem;
      margin-bottom: 0.75rem;
    }

    .logo-icon {
      width: 48px;
      height: 48px;
      color: var(--accent-color);
      opacity: 0.9;
    }

    .header h1 {
      font-size: 3.5rem;
      font-weight: 800;
      letter-spacing: -0.04em;
      color: var(--text-primary);
      margin: 0;
      line-height: 1.1;
    }

    .subtitle {
      color: var(--text-secondary);
      font-size: 1.4rem;
      font-weight: 400;
      max-width: 650px;
      margin-top: 1rem;
      line-height: 1.5;
      letter-spacing: -0.01em;
    }

    @keyframes pulse {
      0% { transform: scale(0.9); opacity: 0.4; }
      50% { transform: scale(1.3); opacity: 1; }
      100% { transform: scale(0.9); opacity: 0.4; }
    }

    @media (max-width: 768px) {
      .header h1 { font-size: 2.75rem; }
      .subtitle { font-size: 1.1rem; }
    }
  `]
})
export class HeaderComponent {
  @Input() backendVersion: string | null = null;
  @Input() backendStartedAt: string | null = null;
  @Input() backendStale = false;

  title = 'doc2ai';
  subtitle = 'Transform documents into clean Markdown locally. A handcrafted experience for high-performance AI integration.';
}
