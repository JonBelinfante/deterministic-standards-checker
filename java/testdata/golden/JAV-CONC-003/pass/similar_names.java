// java-kind: library

package com.example;

import java.text.DateFormatSymbols;
import java.text.SimpleDateFormat;

public class SimilarNames {
    private static final DateFormatSymbols SYMBOLS = new DateFormatSymbols();
    private static final SimpleDateFormatter FORMATTER = new SimpleDateFormatter();
    private static final MySimpleDateFormat OWN = new MySimpleDateFormat();
}
