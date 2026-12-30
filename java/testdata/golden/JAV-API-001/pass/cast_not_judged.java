// java-kind: library

package com.example;

import java.util.Vector;

public class CastNotJudged {
    public void run(Object other) {
        Object copy = (Vector) other;
    }
}
