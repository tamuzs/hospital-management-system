import { bootstrapApplication } from '@angular/platform-browser';
import { appConfig } from './app/app.config';
import { App } from './app/app';

// Starts the app: renders the root component App with the app-wide setup from appConfig.
bootstrapApplication(App, appConfig)
  .catch((err) => console.error(err));
