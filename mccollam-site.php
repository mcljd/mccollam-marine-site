<?php
/**
 * Plugin Name: McCollam Marine Site
 * Description: Serves the redesigned McCollam Marine pages. Deactivate this plugin to return to the previous design.
 * Version: 1.3.0
 * Author: McLaughlin Digital
 * Author URI: https://mclaughlindigital.co.uk
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Find the first block with the given name, searching nested blocks too.
 */
function mccollam_site_find_block( $blocks, $name ) {
	foreach ( $blocks as $block ) {
		if ( isset( $block['blockName'] ) && $name === $block['blockName'] ) {
			return $block;
		}
		if ( ! empty( $block['innerBlocks'] ) ) {
			$found = mccollam_site_find_block( $block['innerBlocks'], $name );
			if ( $found ) {
				return $found;
			}
		}
	}
	return null;
}

/**
 * Put the site's working enquiry form (the Jetpack form saved on the Contact page) into the redesigned page.
 * If anything goes wrong the page keeps its built-in email form.
 */
function mccollam_site_with_enquiry_form( $html, $page_id ) {
	try {
		$post = get_post( $page_id );
		if ( ! $post ) {
			return $html;
		}
		$block = mccollam_site_find_block( parse_blocks( $post->post_content ), 'jetpack/contact-form' );
		if ( ! $block ) {
			return $html;
		}
		$form = render_block( $block );
		if ( ! is_string( $form ) || false === strpos( $form, '<form' ) ) {
			return $html;
		}
		$box = '<div class="form mm-form"><h2 class="h3">Send an enquiry</h2>' . $form . '</div>';
		return preg_replace_callback(
			'/<!--MM_FORM-->.*?<!--\/MM_FORM-->/s',
			function () use ( $box ) {
				return $box;
			},
			$html,
			1
		);
	} catch ( \Throwable $e ) {
		return $html;
	}
}

add_action(
	'template_redirect',
	function () {
		// Only public page views. Add ?mm_old=1 to any page to see the previous design.
		if ( ! is_page() || is_preview() || isset( $_GET['mm_old'] ) || ! isset( $_SERVER['REQUEST_METHOD'] ) || 'GET' !== $_SERVER['REQUEST_METHOD'] ) {
			return;
		}

		// WordPress page ID => redesigned page. Form submissions (POST) are left to WordPress.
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
			3     => 'contact',
			12005 => 'codedok',
		);

		$id = get_queried_object_id();
		if ( ! isset( $pages[ $id ] ) ) {
			return;
		}

		$file = __DIR__ . '/wp/' . $pages[ $id ] . '.html';
		if ( ! is_readable( $file ) ) {
			return;
		}

		$html = file_get_contents( $file );
		if ( false === $html ) {
			return;
		}
		if ( 'contact' === $pages[ $id ] ) {
			$html = mccollam_site_with_enquiry_form( $html, $id );
		}

		status_header( 200 );
		header( 'Content-Type: text/html; charset=utf-8' );
		// Keep saved copies short-lived so updates show quickly.
		header( 'Cache-Control: public, max-age=300, must-revalidate' );
		echo $html; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped
		exit;
	},
	1
);
