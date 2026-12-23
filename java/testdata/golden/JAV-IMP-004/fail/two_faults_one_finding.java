// java-kind: library

package com.example;

import java.util.List;

import java.util.Map;
import static java.lang.Math.max;

public class TwoFaultsOneFinding {
    private List<String> names;
    private Map<String, String> pairs;

    int computeLarger(int first, int second) {
        return max(first, second);
    }
}
