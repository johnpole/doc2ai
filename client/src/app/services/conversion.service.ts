import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';

export interface ConversionResult {
  filename: string;
  status: string;
  content: string;
  output_file: string;
}

export interface BackendHealth {
  status: string;
  service: string;
  version: string;
  started_at: string;
  ocr_pipeline: string;
}

@Injectable({
  providedIn: 'root'
})
export class ConversionService {
  private apiUrl = 'http://localhost:8000';

  constructor(private http: HttpClient) {}

  getSupportedFormats(): Observable<{ extensions: string[] }> {
    return this.http.get<{ extensions: string[] }>(`${this.apiUrl}/formats`);
  }

  getHealth(): Observable<BackendHealth> {
    return this.http.get<BackendHealth>(`${this.apiUrl}/health`);
  }

  convertFile(file: File): Observable<ConversionResult> {
    const formData = new FormData();
    formData.append('file', file);
    return this.http.post<ConversionResult>(`${this.apiUrl}/convert`, formData);
  }
}
