// java-kind: library

package com.example;

// Größe, café and $total in a comment are not identifiers.
public class NonAsciiInLiteralsAndComments {
    /** The price, such as $5 or 5 €. */
    private final String price = "$5 for a café";
    private final char sign = '€';
    private final String note = """
        naïve résumé
        """;
}
