<?xml version="1.0" encoding="UTF-8"?>
<!--
  Diplomatic transcription: TEI files_xml/X_diplomatic.xml → docs/…/X_diplomatic.html
  Run with Saxon (python build.py).

  Each folio (<pb/>) becomes a <section class="folio" id="page-…">, and each
  manuscript column inside it (<cb n="a"/>) a <div class="ms-column"> with its
  own position label ("247v a", "247v b"…). Because a sticky label only stays
  stuck inside its own column, labels replace each other while scrolling
  instead of piling up.
-->
<xsl:stylesheet version="3.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns:tei="http://www.tei-c.org/ns/1.0"
    exclude-result-prefixes="tei">

  <xsl:include href="common.xsl"/>

  <xsl:template match="/">
    <html lang="fr">
      <xsl:call-template name="page-head"/>
      <body>
        <div class="wrapper">
          <!-- header and title bar stick together (js/layout.js measures them) -->
          <div id="top-bars">
            <xsl:call-template name="site-header"/>
            <xsl:call-template name="edition-bar">
              <xsl:with-param name="this-view" select="'diplomatic'"/>
              <xsl:with-param name="other-view" select="'normalised'"/>
              <xsl:with-param name="other-label" select="'Édition interprétative'"/>
            </xsl:call-template>
          </div>
          <div class="with-sidebar">
            <aside id="page-index" aria-label="Folios">
              <ul>
                <xsl:for-each select="//tei:body/tei:pb">
                  <li><a href="#page-{@n}"><xsl:value-of select="@n"/></a></li>
                </xsl:for-each>
              </ul>
            </aside>
            <main id="edition-text">
              <xsl:apply-templates select="//tei:body"/>
            </main>
          </div>
          <xsl:call-template name="site-footer"/>
        </div>
        <xsl:call-template name="scroll-to-top"/>
        <script src="{$root}js/folio-nav.js"></script>
        <script src="{$root}js/edition.js"></script>
      </body>
    </html>
  </xsl:template>

  <xsl:template match="tei:body">
    <div class="text" lang="fro">
      <xsl:for-each-group select="node()" group-starting-with="tei:pb">
        <xsl:choose>
          <xsl:when test="current-group()[1][self::tei:pb]">
            <xsl:call-template name="folio"/>
          </xsl:when>
          <!-- anything before the first <pb/> -->
          <xsl:otherwise>
            <xsl:apply-templates select="current-group()"/>
          </xsl:otherwise>
        </xsl:choose>
      </xsl:for-each-group>
    </div>
  </xsl:template>

  <!-- Context: a group of nodes starting with a <pb/> -->
  <xsl:template name="folio">
    <xsl:variable name="pb" select="current-group()[1]"/>
    <xsl:variable name="folio-nodes" select="current-group()"/>
    <section class="folio" id="page-{$pb/@n}">
      <xsl:for-each-group select="$folio-nodes[position() gt 1]" group-starting-with="tei:cb">
        <xsl:variable name="cb" select="current-group()[1][self::tei:cb]"/>
        <xsl:variable name="content" select="current-group() except $cb"/>
        <!-- column a is the one opened by the <pb/>; each <cb/> opens the next -->
        <xsl:variable name="index"
                      select="if ($cb) then count($folio-nodes[self::tei:cb][. &lt;&lt; $cb]) + 2 else 1"/>
        <xsl:if test="$content[self::* or normalize-space(.)]">
          <div class="ms-column">
            <div class="position-label pagebreak">
              <a href="{$facsimileBase}{$pb/@facs}" target="_blank" rel="noopener noreferrer">
                <xsl:value-of select="$pb/@n"/>
                <xsl:text> </xsl:text>
                <!-- the letter given by <cb n="b"/>, or the place of the column -->
                <xsl:value-of select="($cb/@n, substring('abcdefghijklmnopqrstuvwxyz', $index, 1))[1]"/>
                <span class="sr-only"> (numérisation, nouvel onglet)</span>
              </a>
            </div>
            <xsl:apply-templates select="$content"/>
          </div>
        </xsl:if>
      </xsl:for-each-group>
    </section>
  </xsl:template>

  <xsl:template match="tei:l">
    <xsl:call-template name="verse-line"/>
  </xsl:template>

  <!-- diplomatic text keeps its spacing exactly as encoded -->
  <xsl:template match="text()">
    <xsl:value-of select="."/>
  </xsl:template>

</xsl:stylesheet>
