// java-kind: library

package com.example;

import java.util.ArrayList;
import java.util.List;

public class SimilarNames {
    private final List<StackTraceElement> frames = new ArrayList<>();
    private final List<String> stack = new ArrayList<>();
    private int vector;
    private StringBuilder buffer = new StringBuilder();
    private Vectors vectors;
    private HashtableOwner owner;
}
