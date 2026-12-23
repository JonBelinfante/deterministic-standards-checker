// java-kind: library

package com.example;

import java.util.*;

import static java.lang.Math.*;

public class TwoWildcardImports {
    private List<String> names;

    int computeLarger(int first, int second) {
        return max(first, second);
    }
}
