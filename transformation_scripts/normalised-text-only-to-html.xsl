<?xml version="1.0" encoding="UTF-8"?>
<!--
  Text-only fragment of the interpretative edition:
  TEI files_xml/X_normalised.xml → docs/xii/X_text-only.html
  Not a page: docs/js/synoptic.js loads it and copies its lines
  (by their id, l0001…) into the synoptic view.
  Run with Saxon (python build.py).
-->
<xsl:stylesheet version="3.0"
    xmlns:xsl="http://www.w3.org/1999/XSL/Transform"
    xmlns:tei="http://www.tei-c.org/ns/1.0"
    exclude-result-prefixes="tei">

  <xsl:include href="common.xsl"/>

  <xsl:template match="/">
    <div class="edition-text">
      <xsl:apply-templates select="//tei:body"/>
    </div>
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
