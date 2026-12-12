<?xml version="1.0" encoding="UTF-8"?>
<!--
  Interpretative edition: TEI files_xml/X_normalised.xml → docs/…/X_normalised.html
  Run with Saxon (python build.py).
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
              <xsl:with-param name="this-view" select="'normalised'"/>
              <xsl:with-param name="other-view" select="'diplomatic'"/>
              <xsl:with-param name="other-label" select="'Édition diplomatique'"/>
            </xsl:call-template>
          </div>
          <div class="with-sidebar">
            <!--
              Reserved for a future table of contents (episodes of the story):
              the sidebar is only written when it has entries, so for now the
              text takes the whole width.
            -->
            <xsl:if test="//tei:body/tei:pb">
              <aside id="page-index">
                <ul>
                  <xsl:for-each select="//tei:body/tei:pb">
                    <li><a href="#page-{@n}"><xsl:value-of select="@n"/></a></li>
                  </xsl:for-each>
                </ul>
              </aside>
            </xsl:if>
            <main id="edition-text">
              <xsl:apply-templates select="//tei:body"/>
            </main>
          </div>
          <xsl:call-template name="site-footer"/>
        </div>
        <xsl:call-template name="scroll-to-top"/>
      </body>
    </html>
  </xsl:template>

  <xsl:template match="tei:body">
    <div class="text" lang="fro">
      <xsl:apply-templates/>
    </div>
  </xsl:template>

  <xsl:template match="tei:l">
    <xsl:call-template name="verse-line">
      <xsl:with-param name="show-number" select="true()"/>
    </xsl:call-template>
  </xsl:template>

  <!-- the editor's notes (\footnote in the LaTeX) are not shown for now -->
  <xsl:template match="tei:note"/>

  <!-- runs of spaces become one, and a verse is trimmed at both ends: the
       spaces between the words and the elements of a verse are kept -->
  <xsl:template match="text()">
    <xsl:variable name="verse-text" select="ancestor::tei:l[1]//text()[not(ancestor::tei:note)]"/>
    <xsl:variable name="spaced" select="replace(., '\s+', ' ')"/>
    <xsl:variable name="start-trimmed"
                  select="if (. is $verse-text[1]) then replace($spaced, '^ ', '') else $spaced"/>
    <xsl:value-of select="if (empty($verse-text)) then normalize-space(.)
                          else if (. is $verse-text[last()]) then replace($start-trimmed, ' $', '')
                          else $start-trimmed"/>
  </xsl:template>

</xsl:stylesheet>
