import { Component, signal, inject } from '@angular/core';
import { SearchBar } from './search-bar/search-bar';
import { CoverageResults } from './coverage-results/coverage-results';
import { CoverageService, CoverageResult } from './services/coverage.service';

@Component({
  selector: 'app-root',
  imports: [SearchBar, CoverageResults],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  private coverageService = inject(CoverageService);

  searchedAddress = signal<string>('');
  coverageData = signal<CoverageResult | null>(null);
  isLoading = signal<boolean>(false);
  errorMessage = signal<string>('');

  handleSearch(address: string) {
    this.searchedAddress.set(address);
    this.errorMessage.set('');
    this.isLoading.set(true);

    this.coverageService.getCoverage(address).subscribe({
      next: (data) => {
        this.coverageData.set(data);
        this.isLoading.set(false);
      },
      error: (error) => {
        this.errorMessage.set(error.message);
        this.coverageData.set(null);
        this.isLoading.set(false);
      }
    });
  }
}
