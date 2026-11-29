# Next.js template

This is a Next.js template with shadcn/ui.

## Adding components

To add components to your app, run the following command:

```bash
npx shadcn@latest add button
```

This will place the ui components in the `components` directory.

## Using components

To use the components in your app, import them as follows:

```tsx
import { Button } from "@/components/ui/button";
```




Responsibilities
Folder	Responsibility
components/post-card	UI only
services	Application-level post operations
providers	Communicate with external data sources
mappers	Convert external responses to your application format
schemas	Validate incoming API responses
types	Shared TypeScript contracts
app/api	Optional Next.js server-side API endpoints
lib	Shared infrastructure
