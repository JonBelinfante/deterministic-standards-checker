// java-kind: library

package com.example;

import java.util.Map;
import java.util.Map.Entry;

import static java.util.Map.entry;

public class SimilarImportsNotRepeated {
    private Map<String, String> pairs;
    private Entry<String, String> pair = entry("first", "second");
}
