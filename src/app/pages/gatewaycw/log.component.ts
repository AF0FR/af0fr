import { Component, OnDestroy, inject, output } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { HttpClient } from '@angular/common/http';
import { finalize } from 'rxjs';
import { environment } from '../../../environments/environment';

interface Dispatch {
  message: string;
  context: string;
  source: string | null;
}
interface Entry extends Dispatch {
  started: string;
  band: string;
  kind: string;
  control: string;
  stations: string[];
}

const central = new Intl.DateTimeFormat('en-US', {
  timeZone: 'America/Chicago', weekday: 'short', month: 'short', day: 'numeric',
  year: 'numeric', hour: 'numeric', minute: '2-digit', timeZoneName: 'short'
});
const year = new Intl.DateTimeFormat('en-US', { timeZone: 'America/Chicago', year: 'numeric' });

export function nextSlot(now: number, monthly: boolean) {
  // Tuesday evenings in Chicago always fall on Wednesday UTC.
  const candidate = new Date(now);
  candidate.setUTCHours(0, monthly ? 30 : 0, 0, 0);
  candidate.setUTCDate(candidate.getUTCDate() + (10 - candidate.getUTCDay()) % 7);
  for (;;) {
    const parts = central.formatToParts(candidate);
    const get = (key: string) => parts.find(p => p.type === key)?.value;
    const time = candidate.getTime() + (get('hour') === '6' ? 3600000 : 0);
    if (time > now && (!monthly || Number(get('day')) <= 7)) return time;
    candidate.setUTCDate(candidate.getUTCDate() + 7);
  }
}

@Component({
  standalone: true,
  selector: 'gcw-log',
  imports: [FormsModule],
  templateUrl: './log.component.html',
  styleUrls: ['./gateway-cw.page.css', './log.component.css']
})
export class LogComponent implements OnDestroy {
  practice = output<string>();
  private http = inject(HttpClient);
  private url = environment.apiUrl + '/gateway-cw/log';
  format = (date: string | number) => central.format(new Date(date));
  now = Date.now();
  timer = setInterval(() => this.now = Date.now(), 30000);
  entries: Entry[] = [];
  selectedYear = year.format(this.now);
  status = 'Loading the log…';
  feedback = '';
  busy = false;
  key = '';
  started = '';
  roster = '';
  lookup = '';
  card?: Entry;
  contact = '';
  draft: Entry = {started:'', kind:'Net', control:'', band:'40m', stations:[], message:'', context:'', source:null};
  samples: Dispatch[] = [
    {message:'WHAT HATH GOD WROUGHT', context:'On May 24, 1844, Samuel Morse sent these words from Washington to Baltimore. Compare the paper tape with the International Morse version you hear here.', source:'https://www.loc.gov/resource/mcc.019/?sp=1'},
    {message:'THE OLD TRAIL BECAME TELEGRAPH ROAD', context:'A modern summary of Lisa Gendron’s account of the poles that followed the King’s Trace south of St. Louis.', source:'https://jeffcomohistory.org/LisasHistoryArticles/JeffCountyHistory.pdf#page=2'},
    {message:'ST LOUIS TO NEW ORLEANS JULY 27 1850', context:'A practice dispatch commemorating the completion of the People’s Line. The cities exchanged messages that day.', source:'https://ldsgenealogy.com/MO/books/History-of-Saint-Louis-City-and-County-from-the-earliest-periods-to-the-present-day-including-biographical-sketches-of-representative-men-part-96.htm'}
  ];
  sample = this.samples[0];

  constructor() { this.load(); }
  ngOnDestroy() { clearInterval(this.timer); }

  slot(monthly: boolean) {
    const time = nextSlot(this.now, monthly);
    const minutes = Math.ceil((time - this.now) / 60000);
    return this.format(time) + ' · ' + Math.floor(minutes / 1440) + 'd ' +
      Math.floor(minutes / 60) % 24 + 'h ' + minutes % 60 + 'm';
  }

  load() {
    this.http.get<Entry[]>(this.url).subscribe({
      next: rows => { this.entries = rows; this.status = ''; },
      error: () => this.status = 'The log is unavailable. Try again later.'
    });
  }

  get years() {
    return [...new Set([year.format(this.now), ...this.entries.map(e => year.format(new Date(e.started)))])];
  }
  get records() {
    return this.entries.filter(e => year.format(new Date(e.started)) === this.selectedYear);
  }
  get totals() {
    const lines = this.records.flatMap(e => e.stations);
    const states = new Set(lines.map(s => s.split(' ')[1]).filter(Boolean));
    return { checkins: lines.length, stations: new Set(lines.map(s => s.split(' ')[0])).size,
      states: [...states].sort().join(', ') };
  }
  get matches() {
    return this.entries.filter(e => e.kind === 'Special event' &&
      e.stations.some(s => s.split(' ')[0] === this.lookup.trim().toUpperCase()));
  }
  print(entry: Entry) {
    this.card = entry;
    this.contact = this.lookup.trim().toUpperCase();
    setTimeout(() => { window.print(); this.card = undefined; });
  }
  publish() {
    if (this.busy) return;
    const body = {...this.draft, started: this.started + ':00Z',
      control: this.draft.control.trim().toUpperCase(), message: this.draft.message.trim().toUpperCase(),
      source: this.draft.source || null,
      stations: this.roster.toUpperCase().split(/\r?\n/).map(s => s.trim().replace(/\s+/g,' ')).filter(Boolean)};
    this.busy = true;
    this.feedback = '';
    this.http.post<Entry>(this.url, body, {headers:{Authorization:'Bearer ' + this.key.trim()}})
      .pipe(finalize(() => { this.busy = false; this.key = ''; })).subscribe({
        next: entry => {
          this.selectedYear = year.format(new Date(entry.started));
          this.load();
          this.feedback = 'Published to the public log.';
          this.roster = this.started = this.draft.message = this.draft.context = '';
          this.draft.source = null;
        },
        error: err => this.feedback = err.status === 403 ? 'Publishing is disabled or the key is incorrect.'
          : err.status === 409 ? 'That time and band are already logged.'
          : err.status === 422 ? 'Check the UTC time, call signs, duplicate stations and source URL.'
          : 'Could not publish. Check the log before retrying.'
      });
  }
}
