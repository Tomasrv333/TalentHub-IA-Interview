import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import "./globals.css";
import AccessibilityWidget from "@/components/atoms/AccessibilityWidget";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "Aura Interviewer",
  description: "Plataforma de entrevistas potenciada por IA",
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="es"
      suppressHydrationWarning
      className={`${geistSans.variable} ${geistMono.variable} h-full antialiased`}
    >
      <head>
        {/* Restore a11y settings before React hydrates to avoid FOUC */}
        <script
          dangerouslySetInnerHTML={{
            __html: `try{var s=JSON.parse(localStorage.getItem('aura-a11y-settings')||'{}');var h=document.documentElement;if(s.fontSize&&s.fontSize!=='default')h.dataset.a11yFontSize=s.fontSize;if(s.zoom&&s.zoom!=='100')h.dataset.a11yZoom=s.zoom;if(s.contrast==='high')h.dataset.a11yContrast='high';if(s.colorblind&&s.colorblind!=='none')h.dataset.a11yColorblind=s.colorblind;if(s.font&&s.font!=='geist')h.dataset.a11yFont=s.font;if(s.spacing&&s.spacing!=='default')h.dataset.a11ySpacing=s.spacing;}catch(e){}`,
          }}
        />
      </head>
      <body className="min-h-full flex flex-col">
        {/* Hidden SVG with colorblindness simulation filters */}
        <svg
          aria-hidden="true"
          focusable="false"
          className="sr-only absolute"
          xmlns="http://www.w3.org/2000/svg"
        >
          <defs>
            <filter id="filter-deuteranopia">
              <feColorMatrix
                type="matrix"
                values="0.367 0.861 -0.228 0 0
                        0.280 0.673  0.047 0 0
                       -0.012 0.043  0.969 0 0
                        0     0      0     1 0"
              />
            </filter>
            <filter id="filter-protanopia">
              <feColorMatrix
                type="matrix"
                values="0.152 1.053 -0.205 0 0
                        0.115 0.786  0.099 0 0
                       -0.004 -0.048 1.052 0 0
                        0      0     0     1 0"
              />
            </filter>
            <filter id="filter-tritanopia">
              <feColorMatrix
                type="matrix"
                values="1.256 -0.077 -0.179 0 0
                       -0.078  0.931  0.148 0 0
                        0.005  0.691  0.304 0 0
                        0      0      0     1 0"
              />
            </filter>
          </defs>
        </svg>

        {children}

        <AccessibilityWidget />
      </body>
    </html>
  );
}
