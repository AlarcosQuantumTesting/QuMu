import { Component, OnInit } from '@angular/core';
import { ManagerService } from './services/manager.service';
import { UserService } from './services/user.service';
import * as localforage from 'localforage';

@Component({
  selector: 'app-root',
  templateUrl: './app.component.html',
  styleUrls: ['./app.component.css']
})
export class AppComponent implements OnInit {

  title = 'qumuclient';

  public static error: string = ""

  public static quirkUrl = "https://alarcosj.esi.uclm.es/quirk/"

  constructor(public manager: ManagerService, private userService: UserService) { }

  ngOnInit(): void {
    // Clear localforage cache on init for clean local state
    localforage.clear().catch((e: any) => {
      console.warn("Could not clear localforage", e);
    });

    this.manager.showSidebar = true;
  }

  getError() {
    return AppComponent.error
  }

  goToHome() {
    this.manager.showHome = true;
    this.manager.showCircuit = false;
  }


}
