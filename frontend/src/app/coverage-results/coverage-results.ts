import { Component, input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { CoverageResult } from '../services/coverage.service';

@Component({
  selector: 'app-coverage-results',
  imports: [CommonModule],
  templateUrl: './coverage-results.html',
  styleUrl: './coverage-results.css',
})
export class CoverageResults {
  coverageData = input.required<CoverageResult>();
  address = input.required<string>();

  getOperators(): string[] {
    return Object.keys(this.coverageData());
  }

  getTechnologies(): string[] {
    return ['2G', '3G', '4G'];
  }

  getCoverageStatus(operator: string, technology: string): boolean {
    const operatorData = this.coverageData()[operator];
    return operatorData?.[technology as '2G' | '3G' | '4G'] || false;
  }
}