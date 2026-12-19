// Stable spacing and varying heights keep the forest identical on each render.
function Pines({ count, start, end, base, slope, height, color }) {
  return (
    <g fill={color}>
      {Array.from({ length: count }, (_, i) => {
        const t = i / count
        const x = start + (end - start) * t
        const y = base + slope * t + 5 * Math.sin(i * 3)
        const scale = height * (0.72 + 0.28 * Math.cos(i * 17)) / 100
        return <use href="#pine" key={i} transform={'translate(' + x + ' ' + y + ') scale(' + scale + ')'} />
      })}
    </g>
  )
}

export default function Landscape() {
  return (
    <aside>
      <svg className="landscape" viewBox="0 0 700 900" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
        <defs>
          <linearGradient id="sky" x2="0" y2="1">
            <stop stopColor="#a6cbc6" /><stop offset=".41" stopColor="#ffebc5" /><stop offset=".7" stopColor="#f1bd8f" />
          </linearGradient>
          <linearGradient id="water" x2="0" y2="1">
            <stop stopColor="#ffeecc" /><stop offset=".42" stopColor="#9fcac0" /><stop offset="1" stopColor="#357c77" />
          </linearGradient>
          <path id="pine" d="M-2 0V-13L-21 -9L-11 -23L-18 -21L-9 -36L-16 -34L-7 -50L-12 -48L-5 -65L-9 -63L0 -100L9 -63L5 -65L12 -48L7 -50L16 -34L9 -36L18 -21L11 -23L21 -9L2 -13V0Z" />
        </defs>
        <path fill="url(#sky)" d="M0 0H700V900H0Z" />
        <circle fill="#f99a62" cx="449" cy="277" r="83" />
        <path fill="#fff2d5" opacity=".75" d="M-30 240L87 229L156 235L238 241ZM377 269L455 261L495 263L554 255L725 269ZM78 288L207 278L326 288Z" />
        <path fill="none" stroke="#254e48" strokeLinecap="round" strokeWidth="3" d="M225 195Q238 195 244 205Q251 193 266 193M275 165Q284 165 289 171Q295 163 305 164M290 215Q298 214 303 221Q308 213 319 212" />
        <path fill="#c39e84" d="M0 418L73 337L153 409L284 341L369 390L480 317L511 339L595 299L700 365V580H0Z" />
        <path fill="#718d87" d="M0 373L128 420L206 338L243 323L306 252L336 288L353 295L446 398L501 421L586 371L700 434V611H0Z" />
        <path fill="#426d69" d="M306 252L336 288L353 295L446 398L501 421L575 523L358 420L315 337L276 393L298 319Z" />
        <path fill="#ffefd1" d="M161 385L206 338L243 323L306 252L336 288L353 295L398 346L351 315L325 309L308 282L298 319L289 308L249 360L262 327L230 347L222 341Z" />
        <path fill="#78958a" d="M700 295L640 341L606 349L549 414L515 426L463 488L351 530L239 594H700Z" />
        <path fill="#4e7d74" d="M700 315L629 400L605 390L573 427L528 448L487 500L358 554L700 595Z" />
        <path fill="#386761" d="M0 332L73 381L153 403L233 461L307 484L441 560H0Z" />
        <path fill="url(#water)" d="M0 553H700V900H0Z" />
        <path fill="#ffe4ad" d="M386 554H504L430 564L492 571L405 575L469 587L378 592L477 601L348 617L431 597L367 588L424 570L360 568Z" />
        <path fill="#235a54" d="M700 446L498 553L410 566L512 575L700 588ZM0 426L334 564L407 576L317 580L0 616Z" />
        <Pines count={64} start={0} end={338} base={439} slope={136} height={48} color="#235a54" />
        <Pines count={45} start={510} end={711} base={558} slope={-110} height={45} color="#235a54" />
        <path fill="#c5e1cb" d="M76 633L273 629L193 634ZM320 656L556 649L422 657ZM205 685L395 681L321 686ZM431 611L574 608L544 612Z" />
        <path fill="#174a43" d="M0 566L244 670L320 687L0 715ZM700 523L468 684L377 708L700 739Z" />
        <Pines count={37} start={0} end={247} base={588} slope={92} height={119} color="#174a43" />
        <Pines count={34} start={459} end={716} base={703} slope={-175} height={113} color="#174a43" />
        <path fill="#103932" d="M0 711Q224 803 370 774T700 648V901H0Z" />
        <Pines count={19} start={-22} end={217} base={780} slope={48} height={273} color="#103932" />
        <Pines count={22} start={447} end={730} base={832} slope={-135} height={238} color="#103932" />
        <g fill="#0c302c">
          <use href="#pine" transform="translate(65 914) scale(5.1)" />
          <use href="#pine" transform="translate(145 931) scale(3.45)" />
          <use href="#pine" transform="translate(645 899) scale(5.2)" />
          <use href="#pine" transform="translate(566 928) scale(3.2)" />
        </g>
      </svg>
      <div className="brand">
        <svg viewBox="0 0 52 40" fill="none" stroke="currentColor" strokeWidth="4" strokeLinejoin="round" aria-hidden="true">
          <path d="M3 34L22 5L40 34H3ZM30 18L36 11L49 34H40M13 19L20 22L25 17L31 20" />
        </svg>
        Visovi
      </div>
    </aside>
  )
}
