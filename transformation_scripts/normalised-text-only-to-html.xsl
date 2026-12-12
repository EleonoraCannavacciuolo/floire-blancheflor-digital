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

  <xsl:template match="text()">
    <xsl:value-of select="normalize-space(.)"/>
  </xsl:template>

</xsl:stylesheet>
