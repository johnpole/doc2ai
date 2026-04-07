import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { HeaderComponent } from './components/header/header';
import { FooterComponent } from './components/footer/footer';
import { DropZoneComponent } from './components/drop-zone/drop-zone';
import { PreviewerComponent } from './components/previewer/previewer';
import {
  BackendHealth,
  ConversionService,
  ConversionResult,
} from './services/conversion.service';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [
    CommonModule, 
    HeaderComponent, 
    FooterComponent, 
    DropZoneComponent, 
    PreviewerComponent
  ],
  template: `
    <div class="app-container">
      <app-header
        [backendVersion]="backendHealth?.version ?? null"
        [backendStartedAt]="backendStartedAtLabel"
        [backendStale]="backendStale">
      </app-header>
      
      <main class="animate-fade-in">
        <app-drop-zone 
          (fileSelect)="onFileSelected($event)"
          [isProcessing]="isProcessing"
          [error]="error">
        </app-drop-zone>

        @if (result) {
          <app-previewer 
            [filename]="result.filename"
            [content]="result.content"
            (download)="onDownload()">
          </app-previewer>
        }
      </main>

      <app-footer></app-footer>
    </div>
  `
})
export class App {
  private readonly expectedBackendVersion = '2026-04-07-ocr-ui-sync';

  isProcessing = false;
  error: string | null = null;
  result: ConversionResult | null = null;
  backendHealth: BackendHealth | null = null;
  backendStartedAtLabel: string | null = null;
  backendStale = false;

  constructor(private conversionService: ConversionService) {
    this.loadBackendHealth();
  }

  onFileSelected(file: File) {
    this.isProcessing = true;
    this.error = null;
    this.result = null;

    this.conversionService.convertFile(file).subscribe({
      next: (res) => {
        this.result = res;
        this.isProcessing = false;
      },
      error: (err) => {
        console.error('Conversion error:', err);
        this.error = err.error?.detail || 'Could not connect to the local backend. Is api.py running?';
        this.isProcessing = false;
      }
    });
  }

  onDownload() {
    if (!this.result) return;
    const blob = new Blob([this.result.content], { type: 'text/markdown' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = this.result.output_file || `${this.result.filename.split('.')[0]}.md`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  }

  private loadBackendHealth() {
    this.conversionService.getHealth().subscribe({
      next: (health) => {
        this.backendHealth = health;
        this.backendStartedAtLabel = this.formatStartedAt(health.started_at);
        this.backendStale = health.version !== this.expectedBackendVersion;
      },
      error: () => {
        this.backendHealth = null;
        this.backendStartedAtLabel = null;
        this.backendStale = true;
      }
    });
  }

  private formatStartedAt(value: string): string {
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) {
      return value;
    }

    return date.toLocaleTimeString([], {
      hour: 'numeric',
      minute: '2-digit'
    });
  }
}
