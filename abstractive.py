
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" fill="none">

  <defs>
    <linearGradient id="branchGradient" x1="20" y1="80" x2="80" y2="20" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#9254E8"/>
      <stop offset="50%" stop-color="#ED55A5"/>
      <stop offset="100%" stop-color="#398EEA"/>
    </linearGradient>

    <linearGradient id="leftGradient" x1="20" y1="20" x2="45" y2="45" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#FFB45E"/>
      <stop offset="100%" stop-color="#ED55A5"/>
    </linearGradient>

    <linearGradient id="rightGradient" x1="55" y1="45" x2="85" y2="15" gradientUnits="userSpaceOnUse">
      <stop offset="0%" stop-color="#9254E8"/>
      <stop offset="100%" stop-color="#398EEA"/>
    </linearGradient>
  </defs>

  <!-- Central input branching into two outputs -->
  <path
    d="M50 76 V53 C50 46 45 42 39 36 L25 22
       M50 53 C50 46 55 42 61 36 L75 22"
    stroke="url(#branchGradient)"
    stroke-width="7"
    stroke-linecap="round"
    stroke-linejoin="round"
  />

  <!-- Input node -->
  <circle cx="50" cy="79" r="10" fill="#9254E8"/>

  <!-- Output nodes -->
  <circle cx="22" cy="19" r="10" fill="url(#leftGradient)"/>
  <circle cx="78" cy="19" r="10" fill="url(#rightGradient)"/>

  <!-- Small central highlight -->
  <circle cx="50" cy="53" r="5" fill="#ED55A5"/>

</svg>
