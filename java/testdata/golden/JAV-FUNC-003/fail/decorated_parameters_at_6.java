// java-kind: library

package com.example;

import java.util.List;
import java.util.Map;

public class DecoratedParametersAt6 {
    public void run(
            final int first,
            @Deprecated(since = "1", forRemoval = true) String second,
            Map<String, Map<String, Integer>> third,
            int[] fourth,
            final List<String> fifth,
            Map<String, List<String>> sixth) {
    }
}
