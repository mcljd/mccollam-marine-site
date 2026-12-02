<?php
/**
 * Plugin Name: McCollam Marine Site
 * Description: Serves the redesigned McCollam Marine pages. Deactivate this plugin to return to the previous design.
 * Version: 1.0.0
 * Author: MCL Tech
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_action(
	'template_redirect',
	function () {
		// Only public page views. Add ?mm_old=1 to any page to see the previous design.
		if ( ! is_page() || is_preview() || isset( $_GET['mm_old'] ) ) {
			return;
		}

		// WordPress page ID => redesigned page. The contact page is left alone so its enquiry form keeps working.
		$pages = array(
			10507 => 'index',
			2     => 'about',
			10616 => 'services',
			29    => 'passenger-boat-coding',
			60    => 'boat-surveys',
			32    => 'stability',
			30    => 'fishing-vessels',
			31    => 'boat-design',
			89    => 'gallery',
			457   => 'terms',
		);

		$id = get_queried_object_id();
		if ( ! isset( $pages[ $id ] ) ) {
			return;
		}

		$file = __DIR__ . '/wp/' . $pages[ $id ] . '.html';
		if ( ! is_readable( $file ) ) {
			return;
		}

		status_header( 200 );
		header( 'Content-Type: text/html; charset=utf-8' );
		readfile( $file );
		exit;
	},
	1
);
