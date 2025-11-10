import { Component, signal } from '@angular/core';
import { SearchBar } from './search-bar/search-bar';

@Component({
  selector: 'app-root',
  imports: [SearchBar],
  templateUrl: './app.html',
  styleUrl: './app.css'
})
export class App {
  searchedAddress = signal<string>('');

  handleSearch(address: string) {
    this.searchedAddress.set(address);
    console.log('Searching for address:', address);
    // TODO: Call backend API to get coverage
  }
}
