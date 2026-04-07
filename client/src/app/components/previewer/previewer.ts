import { Component, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { MarkdownModule } from 'ngx-markdown';

@Component({
  selector: 'app-previewer',
  standalone: true,
  imports: [CommonModule, MarkdownModule],
  templateUrl: './previewer.html',
  styleUrls: ['./previewer.css']
})
export class PreviewerComponent {
  @Input() filename: string = '';
  @Input() content: string = '';
  @Output() download = new EventEmitter<void>();

  copied = false;

  copyToClipboard() {
    navigator.clipboard.writeText(this.content).then(() => {
      this.copied = true;
      setTimeout(() => (this.copied = false), 2000);
    });
  }
}
