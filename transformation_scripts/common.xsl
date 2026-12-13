<?xml version="1.0" encoding="UTF-8"?>
<!--
  Parts shared by all the edition stylesheets: page head, site header and
  footer, the edition title bar, the "back to top" button, and the templates
  for inline TEI elements. Included by diplomatic-to-html.xsl,
  normalised-to-html.xsl and normalised-text-only-to-html.xsl.

  The static pages (docs/index.html, xii.html, xiii.html, compare_xii.html)
  are written by hand: if you change the header or footer here, change them
  there too.
-->
<xsl:stylesheet version="3.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns:tei="http://www.tei-c.org/ns/1.0"
    xmlns:xs="http://www.w3.org/2001/XMLSchema"
    xmlns:f="urn:floire-blancheflor:functions"
    exclude-result-prefixes="tei xs f">

  <xsl:output method="html" html-version="5" encoding="UTF-8" indent="yes"
              include-content-type="no"/>

  <!-- Edition pages live one folder below docs/ -->
  <xsl:variable name="root" select="'../'"/>

  <xsl:variable name="site-title" select="'Floire et Blancheflor'"/>
  <xsl:variable name="edition-title" select="string(//tei:titleStmt/tei:title)"/>
  <xsl:variable name="facsimileBase" select="string(//tei:idno[@type='gallica'])"/>
  <xsl:variable name="manuscriptCode" select="string(//tei:idno[@type='manuscriptCode'])"/>
  <!-- "Manuscrit numérisé" opens the facsimile at the first folio of the text;
       the page breaks are in the diplomatic file only -->
  <xsl:variable name="diplomatic-file"
                select="resolve-uri($manuscriptCode || '_diplomatic.xml', base-uri(/))"/>
  <xsl:variable name="first-facs"
                select="string((doc($diplomatic-file)//tei:body//tei:pb/@facs)[1])"/>
  <xsl:variable name="repository"
                select="'https://github.com/EleonoraCannavacciuolo/floire-blancheflor-digital'"/>

  <!-- ============ Page frame ============ -->

  <xsl:template name="page-head">
    <head>
      <meta charset="UTF-8"/>
      <meta name="viewport" content="width=device-width, initial-scale=1"/>
      <title><xsl:value-of select="$edition-title"/> · <xsl:value-of select="$site-title"/></title>
      <link rel="preload" href="{$root}fonts/Junicode.woff2" as="font" type="font/woff2" crossorigin="anonymous"/>
      <link rel="preload" href="{$root}fonts/SourceSans3.woff2" as="font" type="font/woff2" crossorigin="anonymous"/>
      <script src="{$root}js/theme.js"></script>
      <link rel="stylesheet" href="{$root}style.css"/>
      <script src="{$root}js/layout.js" defer=""></script>
    </head>
  </xsl:template>

  <xsl:template name="site-header">
    <!-- first stop for keyboard users: jump over the bars and the folio list -->
    <a class="skip-link" href="#edition-text">Aller au texte</a>
    <header>
      <h1><a href="{$root}index.html"><em><xsl:value-of select="$site-title"/></em></a></h1>
      <nav>
        <ul>
          <!-- the version this edition belongs to (D is the only manuscript of the second, XIIIth-century, version) -->
          <li><a href="{$root}xii.html">
            <xsl:if test="$manuscriptCode != 'D'"><xsl:attribute name="aria-current">true</xsl:attribute></xsl:if>
            <xsl:text>Première version</xsl:text></a></li>
          <li><a href="{$root}xiii.html">
            <xsl:if test="$manuscriptCode = 'D'"><xsl:attribute name="aria-current">true</xsl:attribute></xsl:if>
            <xsl:text>Seconde version</xsl:text></a></li>
          <!-- light / dark colours, js/theme.js (hidden without JavaScript) -->
          <li class="theme-item"><button type="button" id="theme-switch" class="theme-switch" role="switch"
                  aria-checked="false" title="Mode sombre"><span class="sr-only">Mode sombre</span></button></li>
        </ul>
      </nav>
    </header>
  </xsl:template>

  <!--
    Title bar under the header.
    other-view: "diplomatic" or "normalised", the view the first button links to.
    this-view:  the view of the current page (used for the XML-TEI link).
  -->
  <xsl:template name="edition-bar">
    <xsl:param name="this-view" as="xs:string"/>
    <xsl:param name="other-view" as="xs:string"/>
    <xsl:param name="other-label" as="xs:string"/>
    <div id="edition-title">
      <h2><xsl:value-of select="$edition-title"/></h2>
      <ul>
        <xsl:if test="//tei:body//tei:g[@ref]">
          <!-- switched by js/edition.js; first, so the three buttons common to both views stay put -->
          <li><button type="button" id="toggle-abbreviations" class="button-link" aria-pressed="false"
                      title="Mettre en évidence les abréviations">Abréviations</button></li>
        </xsl:if>
        <li><a href="{$manuscriptCode}_{$other-view}.html" class="button-link"><xsl:value-of select="$other-label"/></a></li>
        <li><a href="{$facsimileBase}{$first-facs}" target="_blank" rel="noopener noreferrer" class="button-link">Manuscrit numérisé<span class="sr-only"> (nouvel onglet)</span></a></li>
        <li><a href="{$repository}/blob/main/files_xml/{$manuscriptCode}_{$this-view}.xml" target="_blank" rel="noopener noreferrer" class="button-link">XML-TEI<span class="sr-only"> (nouvel onglet)</span></a></li>
      </ul>
    </div>
  </xsl:template>

  <xsl:template name="site-footer">
    <footer>
      <div class="footer-content">
        <p>© 2025 Eleonora Cannavacciuolo, Université de Genève</p>
        <div class="footer-links">
          <a href="{$repository}" target="_blank" rel="noopener noreferrer" title="Dépôt GitHub du projet">
            <img src="{$root}assets/github-mark-white.svg" alt="Dépôt GitHub du projet"/><span class="sr-only"> (nouvel onglet)</span>
          </a>
          <a href="https://www.unige.ch/" target="_blank" rel="noopener noreferrer" title="Université de Genève">
            <img src="{$root}assets/Uni_GE_logo.svg" alt="Université de Genève"/><span class="sr-only"> (nouvel onglet)</span>
          </a>
          <a href="https://www.unina.it/" target="_blank" rel="noopener noreferrer" title="Università degli Studi di Napoli Federico II">
            <img src="{$root}assets/UniNA_logo.svg" alt="Università degli Studi di Napoli Federico II"/><span class="sr-only"> (nouvel onglet)</span>
          </a>
        </div>
      </div>
    </footer>
  </xsl:template>

  <xsl:template name="scroll-to-top">
    <button id="scrollToTop" type="button" title="Retour en haut de la page" aria-label="Retour en haut de la page">
      <svg class="icon" viewBox="0 0 16 16" aria-hidden="true" focusable="false"><path d="M8 13.5v-11M3.5 7 8 2.5 12.5 7"/></svg>
    </button>
    <script src="{$root}js/scrollToTop.js"></script>
  </xsl:template>

  <!-- ============ Verse lines ============ -->

  <!--
    One <p class="line"> per <l>. The id (l0001, l0002…) is the line's
    position in the file and is what alignment.json refers to.
    show-number: print the number every 5 lines (interpretative views only).
    Lines next to a lettrine get data-lettrine (the id of the lettrine's
    line) so that the CSS can move them to the right of it.
  -->
  <xsl:template name="verse-line">
    <xsl:param name="show-number" select="false()"/>
    <xsl:variable name="n" as="xs:integer">
      <xsl:number count="tei:l" level="any"/>
    </xsl:variable>
    <!-- a line holding nothing but a lettrine (A, v. 1) takes no height -->
    <xsl:variable name="lettrine-only"
                  select="exists(tei:hi[@rend='lettrine']) and
                          empty((node() except tei:hi[@rend='lettrine'])[self::* or normalize-space(.)])"/>
    <!-- 0 = this line has the lettrine, 1 = the line after it, …; empty if none -->
    <xsl:variable name="self" select="."/>
    <xsl:variable name="lettrine-distance"
                  select="(0 to 3)[
                            let $k := .,
                                $owner := if ($k = 0) then $self else $self/preceding-sibling::*[$k]
                            return (every $s in $self/preceding-sibling::*[position() le $k]
                                    satisfies $s instance of element(tei:l))
                                   and $k lt f:lettrine-reach($owner)][1]"/>
    <p class="line{if ($lettrine-only) then ' lettrine-only' else ''}" id="l{format-number($n, '0000')}">
      <xsl:if test="exists($lettrine-distance)">
        <xsl:attribute name="data-lettrine" select="'l' || format-number($n - $lettrine-distance, '0000')"/>
        <xsl:attribute name="data-lettrine-lines"
                       select="min((f:lettrine-lines((if ($lettrine-distance = 0) then $self
                                    else preceding-sibling::*[$lettrine-distance])/tei:hi[@rend='lettrine'][1]), 3))"/>
      </xsl:if>
      <xsl:call-template name="transposition-attributes"/>
      <span class="ln"><xsl:if test="$show-number and $n mod 5 = 0"><xsl:value-of select="$n"/></xsl:if></span>
      <span class="line-text">
        <xsl:apply-templates/>
        <!-- a transposition sign written in the margin after the line (V) -->
        <xsl:apply-templates select="following-sibling::*[1][self::tei:metamark]" mode="after-line"/>
      </span>
    </p>
  </xsl:template>

  <!-- Number of manuscript lines a lettrine spans: style="line-height:N", 2 by default -->
  <xsl:function name="f:lettrine-lines" as="xs:integer">
    <xsl:param name="hi" as="element()"/>
    <xsl:sequence select="if (matches($hi/@style, 'line-height:\s*[0-9]+'))
                          then xs:integer(replace($hi/@style, '^.*line-height:\s*([0-9]+).*$', '$1'))
                          else 2"/>
  </xsl:function>

  <!--
    How many lines of the page a lettrine in this <l> sits next to (at most 3),
    counting the <l> itself unless it holds only the lettrine. 0 if none.
  -->
  <xsl:function name="f:lettrine-reach" as="xs:integer">
    <xsl:param name="l" as="element()?"/>
    <xsl:variable name="hi" select="$l/tei:hi[@rend='lettrine'][1]"/>
    <xsl:sequence select="
      if (empty($hi) or f:lettrine-lines($hi) le 1) then 0
      else min((f:lettrine-lines($hi), 3))
           + (if (empty(($l/node() except $hi)[self::* or normalize-space(.)])) then 1 else 0)"/>
  </xsl:function>

  <!--
    Transposed words or lines (<seg>/<l> with xml:id and corresp pointing at
    each other): js/edition.js highlights the partner on hover.
  -->
  <xsl:template name="transposition-attributes">
    <xsl:if test="@xml:id and @corresp">
      <xsl:attribute name="data-seg" select="@xml:id"/>
      <xsl:attribute name="data-corresp" select="substring-after(@corresp, '#')"/>
      <xsl:attribute name="title" select="'élément transposé'"/>
    </xsl:if>
  </xsl:template>

  <!-- ============ Inline TEI elements ============ -->

  <xsl:template match="tei:lb">
    <br/>
  </xsl:template>

  <!--
    Abbreviation glyphs: the tooltip gives the abbreviated letters, taken from
    @ref ("#abbr-qui" → "qui"; digits that only tell variants apart are dropped).
    Refs that are not letters are spelled out here.
  -->
  <xsl:variable name="abbreviation-labels" as="map(xs:string, xs:string)"
                select="map {
                  'nasal-tilde'  : 'n ou m (tilde)',
                  'asuper'       : 'a suscrit',
                  'asuperscript' : 'a suscrit',
                  'csuper'       : 'c suscrit',
                  'esuper'       : 'e suscrit',
                  'isuper'       : 'i suscrit',
                  'osuper'       : 'o suscrit',
                  'rsuper'       : 'r suscrit',
                  'ssuper'       : 's suscrit',
                  'usuperscript' : 'u suscrit',
                  'xsuper'       : 'x suscrit',
                  'zsuper'       : 'z suscrit',
                  'orr'          : 'or',
                  'Quesec'       : 'Que'
                }"/>

  <xsl:template match="tei:g[@ref]">
    <xsl:variable name="key" select="replace(substring-after(@ref, '#abbr-'), '[0-9]+$', '')"/>
    <span class="abbreviation"
          title="abréviation : {($abbreviation-labels($key), $key)[1]}">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <xsl:template match="tei:g[starts-with(@type, 'ligature-')]">
    <span class="ligature" title="ligature {substring-after(@type, 'ligature-')}">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <xsl:template match="tei:g[@type = 'pilcrow']">
    <span class="pilcrow" title="pied-de-mouche">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <xsl:template match="tei:g">
    <span class="glyph">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <xsl:template match="tei:hi">
    <span class="hi">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <!--
    Lettrine: @style="line-height:N" is the number of lines it spans in the
    manuscript (2 when not given). The CSS sets it at the start of the line
    and moves the lines next to it to the right, as in the manuscript.
  -->
  <xsl:template match="tei:hi[@rend='lettrine']">
    <xsl:variable name="lines" select="string(f:lettrine-lines(.))"/>
    <span class="lettrine{if ($lines = '1') then ' lettrine-1' else ''}" style="--lines: {$lines}"
          title="lettrine ({$lines} ligne{if ($lines = '1') then '' else 's'})">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <!-- a letter written above the line (\textsuperscript in the LaTeX) -->
  <xsl:template match="tei:hi[@rend='sup']">
    <sup class="hi-sup">
      <xsl:apply-templates/>
    </sup>
  </xsl:template>

  <xsl:template match="tei:hi[@rend='rubric']">
    <span class="rubric">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <xsl:template match="tei:pc">
    <span class="punctuation">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <!-- ============ Scribal corrections ============ -->
  <!--
    Shown as plain text with a tooltip; the classes (del-expunct,
    add-above, other-hand…) leave room for a style in style.css.
  -->

  <xsl:function name="f:hand" as="xs:string">
    <xsl:param name="e" as="element()"/>
    <xsl:sequence select="if ($e/@hand) then ', d’une autre main' else ''"/>
  </xsl:function>

  <!-- expunctuated letters (dots under them) -->
  <xsl:template match="tei:del[@type='dot-below']">
    <span class="del del-expunct{if (@hand) then ' other-hand' else ''}"
          title="exponctué{f:hand(.)}">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <!-- erased letters ("[...]" when they cannot be read) -->
  <xsl:template match="tei:del[@type='erasure']">
    <span class="del del-erasure{if (@ana='dot-below') then ' del-expunct' else ''}"
          title="gratté{if (@ana='dot-below') then ' et exponctué' else ''}{f:hand(.)}">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <xsl:template match="tei:del">
    <span class="del{if (@hand) then ' other-hand' else ''}" title="supprimé{f:hand(.)}">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <!--
    Additions. place="abovee" and place="add" are typos in V for "above".
  -->
  <xsl:template match="tei:add">
    <xsl:variable name="place"
                  select="if (@place = ('above', 'abovee', 'add')) then 'above'
                          else if (@place = 'left') then 'margin'
                          else 'inline'"/>
    <xsl:variable name="label"
                  select="if ($place = 'above') then 'ajout interlinéaire'
                          else if ($place = 'margin') then 'ajout en marge'
                          else 'ajout'"/>
    <!-- an empty <add/> (B, v. 1771) would only show empty brackets -->
    <xsl:if test="node()">
      <span class="add add-{$place}{if (@hand) then ' other-hand' else ''}"
            title="{$label}{f:hand(.)}">
        <xsl:apply-templates/>
      </span>
    </xsl:if>
  </xsl:template>

  <xsl:template match="tei:subst">
    <span class="subst">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <!-- transposition signs ( ″ ) and the words they mark -->
  <xsl:template match="tei:metamark">
    <span class="metamark" title="signe de transposition">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <!-- a sign between two lines belongs to the line before it (see verse-line) -->
  <xsl:template match="tei:metamark[parent::tei:body][preceding-sibling::*[1][self::tei:l]]"/>

  <xsl:template match="tei:metamark" mode="after-line">
    <span class="metamark metamark-margin" title="signe de transposition (marge)">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <xsl:template match="tei:seg">
    <span class="seg">
      <xsl:call-template name="transposition-attributes"/>
      <xsl:apply-templates/>
    </span>
  </xsl:template>

</xsl:stylesheet>
