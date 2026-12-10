package com.flipkart.pages;

/**
 * Value object describing a product as seen on the listing page.
 */
public record ProductCard(int index, String pid, String name, int price) {
}
