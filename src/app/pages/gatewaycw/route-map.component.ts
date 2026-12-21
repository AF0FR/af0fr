import { AfterViewInit, Component, ElementRef, OnDestroy, ViewChild } from '@angular/core';
import * as L from 'leaflet';

const trace = 'https://jeffcomohistory.org/LisasHistoryArticles/JeffCountyHistory.pdf#page=2';
const line = 'https://ldsgenealogy.com/MO/books/History-of-Saint-Louis-City-and-County-from-the-earliest-periods-to-the-present-day-including-biographical-sketches-of-representative-men-part-96.htm';

@Component({
  selector: 'gcw-route-map',
  standalone: true,
  template: `
    <div #canvas role="region" aria-label="Missouri road and telegraph corridor"></div>
    <nav aria-label="Explore places">
      @for (place of places; track place.name) {
        <button [attr.aria-pressed]="selected === place" (click)="focus(place)">{{place.name}}</button>
      }
      <button (click)="overview()">Full route</button>
    </nav>
    <p aria-live="polite"><b>{{selected.name}}</b> · {{selected.note}} <a [href]="selected.source">Read the account ↗</a></p>
    <p>Use the layers menu to compare the King’s Trace (green) and the 1850 connection (rust). Lines connect present-day town centers schematically. Exact pole and station sites remain open research questions.</p>
  `,
  styles: [`
    :host {display:block;grid-column:1/-1;min-width:0}
    div {height:clamp(340px,50vh,510px);isolation:isolate}
    nav {display:flex;flex-wrap:wrap;gap:.5rem;margin:1rem 0}
    button {border:1px solid;padding:.4rem .75rem;cursor:pointer;font-weight:600}
    button[aria-pressed=true] {color:#fff;background:#142f30}
    p {margin:.65rem 0;max-width:80ch}
    a {text-decoration:underline}
  `]
})
export class RouteMapComponent implements AfterViewInit, OnDestroy {
  @ViewChild('canvas') canvas!: ElementRef<HTMLElement>;
  map?: L.Map;
  places = [
    {name:'St. Louis', point:L.latLng(38.627,-90.199), note:'Follow the older road south from the city, or trace the service that opened to Cape Girardeau in March 1850.',source:line},
    {name:'Kimmswick', point:L.latLng(38.365,-90.363), note:'Travelers on the old road reached this area after crossing the Meramec at Gamache’s ferry.',source:trace},
    {name:'Ste. Genevieve', point:L.latLng(37.98,-90.042), note:'The King’s Trace linked this Mississippi settlement with St. Louis.',source:trace},
    {name:'New Madrid', point:L.latLng(36.587,-89.527), note:'The Jefferson County account follows the road this far south.',source:trace},
    {name:'Cape Girardeau', point:L.latLng(37.306,-89.519), note:'The March 21 connection joined this river town to St. Louis on the way to New Orleans.',source:line}
  ];
  selected = this.places[0];
  ngAfterViewInit() {
    const map = this.map = L.map(this.canvas.nativeElement,{scrollWheelZoom:false});
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png',{
      attribution:'© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors', maxZoom:19
    }).addTo(map);
    const road = L.polyline(this.places.slice(0,4).map(p=>p.point),{color:'#142f30',weight:4}).addTo(map);
    const wire = L.polyline([this.places[0].point,this.places[4].point],{color:'#a43e1d',dashArray:'7 6',weight:4}).addTo(map);
    L.control.layers({}, {'King’s Trace':road,'1850 connection':wire}).addTo(map);
    for (const p of this.places) {
      L.circleMarker(p.point,{radius:8,color:'#142f30',fillColor:'#ffc38d',fillOpacity:1})
        .bindTooltip(p.name).on('click',()=>this.focus(p)).addTo(map);
    }
    this.overview();
  }
  focus(place: typeof this.selected) {
    this.selected = place;
    this.map?.setView(place.point,11);
  }
  overview() { this.map?.fitBounds(L.latLngBounds(this.places.map(p=>p.point)),{padding:[24,24]}); }
  ngOnDestroy() { this.map?.remove(); }
}
