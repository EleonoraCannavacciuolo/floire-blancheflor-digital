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
    exclude-result-prefixes="tei xs">

  <xsl:output method="html" html-version="5" encoding="UTF-8" indent="yes"
              include-content-type="no"/>

  <!-- Edition pages live one folder below docs/ -->
  <xsl:variable name="root" select="'../'"/>

  <xsl:variable name="site-title" select="'Floire et Blancheflor'"/>
  <xsl:variable name="edition-title" select="string(//tei:titleStmt/tei:title)"/>
  <xsl:variable name="facsimileBase" select="string(//tei:idno[@type='gallica'])"/>
  <xsl:variable name="manuscriptCode" select="string(//tei:idno[@type='manuscriptCode'])"/>
  <xsl:variable name="repository"
                select="'https://github.com/EleonoraCannavacciuolo/floire-blancheflor-digital'"/>

  <!-- ============ Page frame ============ -->

  <xsl:template name="page-head">
    <head>
      <meta charset="UTF-8"/>
      <title><xsl:value-of select="$edition-title"/> · <xsl:value-of select="$site-title"/></title>
      <link rel="stylesheet" href="{$root}style.css"/>
      <link rel="stylesheet"
            href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.5.0/css/all.min.css"
            crossorigin="anonymous" referrerpolicy="no-referrer"/>
    </head>
  </xsl:template>

  <xsl:template name="site-header">
    <header>
      <h1><a href="{$root}index.html"><em><xsl:value-of select="$site-title"/></em></a></h1>
      <nav>
        <ul>
          <li><a href="{$root}xii.html">Version du XIIe siècle</a></li>
          <li><a href="{$root}xiii.html">Version du XIIIe siècle</a></li>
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
      <span><xsl:value-of select="$edition-title"/></span>
      <ul>
        <li><a href="{$manuscriptCode}_{$other-view}.html" class="button-link"><xsl:value-of select="$other-label"/></a></li>
        <li><a href="{$facsimileBase}" target="_blank" rel="noopener noreferrer" class="button-link">Manuscrit numérisé</a></li>
        <li><a href="{$repository}/blob/main/files_xml/{$manuscriptCode}_{$this-view}.xml" target="_blank" rel="noopener noreferrer" class="button-link">XML-TEI</a></li>
      </ul>
    </div>
  </xsl:template>

  <xsl:template name="site-footer">
    <footer>
      <div class="footer-content">
        <p>© 2025 Eleonora Cannavacciuolo, Université de Genève</p>
        <div class="footer-links">
          <a href="{$repository}" target="_blank" rel="noopener noreferrer" title="Dépôt GitHub du projet">
            <img src="{$root}assets/github-mark-white.svg" alt="Dépôt GitHub du projet"/>
          </a>
          <a href="https://www.unige.ch/" target="_blank" rel="noopener noreferrer" title="Université de Genève">
            <img src="{$root}assets/Uni_GE_logo.svg" alt="Université de Genève"/>
          </a>
        </div>
      </div>
    </footer>
  </xsl:template>

  <xsl:template name="scroll-to-top">
    <button id="scrollToTop" type="button" title="Retour en haut de la page" aria-label="Retour en haut de la page">
      <i class="fa-solid fa-arrow-up" aria-hidden="true"></i>
    </button>
    <script src="{$root}js/scrollToTop.js"></script>
  </xsl:template>

  <!-- ============ Verse lines ============ -->

  <!--
    One <p class="line"> per <l>. The id (l0001, l0002…) is the line's
    position in the file and is what alignment.json refers to.
    show-number: print the number every 5 lines (interpretative views only).
  -->
  <xsl:template name="verse-line">
    <xsl:param name="show-number" select="false()"/>
    <xsl:variable name="n" as="xs:integer">
      <xsl:number count="tei:l" level="any"/>
    </xsl:variable>
    <p class="line" id="l{format-number($n, '0000')}">
      <span class="ln"><xsl:if test="$show-number and $n mod 5 = 0"><xsl:value-of select="$n"/></xsl:if></span>
      <span class="line-text"><xsl:apply-templates/></span>
    </p>
  </xsl:template>

  <!-- ============ Inline TEI elements ============ -->

  <xsl:template match="tei:lb">
    <br/>
  </xsl:template>

  <!-- abbreviation glyphs -->
  <xsl:template match="tei:g">
    <span class="abbreviation" title="{@ref}">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <xsl:template match="tei:hi">
    <span class="highlight">
      <xsl:apply-templates/>
    </span>
  </xsl:template>

  <xsl:template match="tei:hi[@rend='lettrine']">
    <span class="lettrine">
      <xsl:apply-templates/>
    </span>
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

</xsl:stylesheet>
