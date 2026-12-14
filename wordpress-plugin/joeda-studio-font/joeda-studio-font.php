<?php
/*
Plugin Name: JoeDA Studio Font
Description: Loads the JoeDA Studio font (6 weights) on the site and adds it to Elementor's typography font list. Works with free Elementor.
Version: 1.900
Author: Joe D. Angsioco (JoeDA Studio)
License: Plugin code GPLv2 or later. Font files: SIL Open Font License 1.1 (see OFL.txt).
Text Domain: joeda-studio-font
*/

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'JOEDA_FONT_VERSION', '1.900' );
define( 'JOEDA_FONT_URL', plugin_dir_url( __FILE__ ) );

/* Load the @font-face rules on the site (this also covers the Elementor preview). */
function joeda_font_enqueue() {
	wp_enqueue_style( 'joeda-studio-font', JOEDA_FONT_URL . 'css/joeda-studio-font.css', array(), JOEDA_FONT_VERSION );
}
add_action( 'wp_enqueue_scripts', 'joeda_font_enqueue' );
add_action( 'enqueue_block_editor_assets', 'joeda_font_enqueue' );
add_action( 'elementor/editor/after_enqueue_styles', 'joeda_font_enqueue' );

/* Start downloading the Bold file early, because the header logo uses it. */
function joeda_font_preload() {
	echo '<link rel="preload" href="' . esc_url( JOEDA_FONT_URL . 'fonts/JoeDAStudio-Bold.woff2' ) . '" as="font" type="font/woff2" crossorigin>' . "\n";
}
add_action( 'wp_head', 'joeda_font_preload', 1 );

/* Elementor: add a "JoeDA Studio" group at the top of the font list, with the font in it. */
function joeda_font_elementor_group( $groups ) {
	$mine = array( 'joeda_fonts' => 'JoeDA Studio' );
	return array_merge( $mine, $groups );
}
add_filter( 'elementor/fonts/groups', 'joeda_font_elementor_group' );

function joeda_font_elementor_font( $fonts ) {
	$fonts['JoeDA Studio'] = 'joeda_fonts';
	return $fonts;
}
add_filter( 'elementor/fonts/additional_fonts', 'joeda_font_elementor_font' );
