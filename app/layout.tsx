import type { Metadata, Viewport } from "next";
import "./globals.css";
const BASE_PATH = "/Munich-events";
export const metadata: Metadata = { title:"Munich Events", description:"Discover what's happening in Munich.", applicationName:"Munich Events", icons:{icon:`${BASE_PATH}/munich-events-icon.svg`,apple:`${BASE_PATH}/apple-touch-icon.png`}, appleWebApp:{capable:true,statusBarStyle:"default",title:"Munich Events"}, manifest:`${BASE_PATH}/manifest.webmanifest` };
export const viewport: Viewport = {themeColor:"#0b1020",width:"device-width",initialScale:1};
export default function RootLayout({children}:{children:React.ReactNode}) { return <html lang="en"><body>{children}</body></html>; }
