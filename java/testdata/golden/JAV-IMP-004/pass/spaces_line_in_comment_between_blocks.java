// java-kind: library

package com.example;

import java.util.List;
/*
    
 * The static imports follow.
 */
import static java.lang.Math.max;

public class SpacesLineInCommentBetweenBlocks {
    private List<String> names;

    int computeLarger(int first, int second) {
        return max(first, second);
    }
}
