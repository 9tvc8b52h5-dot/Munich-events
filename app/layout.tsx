import type { Metadata, Viewport } from "next";
import "./globals.css";
export const metadata: Metadata = { title:"Munich Events", description:"Discover what's happening in Munich.", applicationName:"Munich Events", icons:{icon:"/munich-events-icon.svg",apple:"/munich-events-icon.svg"}, appleWebApp:{capable:true,statusBarStyle:"default",title:"Munich Events"}, manifest:"/manifest.webmanifest" };
export const viewport: Viewport = {themeColor:"#0b1020",width:"device-width",initialScale:1};
export default function RootLayout({children}:{children:React.ReactNode}) { return <html lang="en"><body>{children}</body></html>; }
