// java-kind: library

package com.example;

public class OtherAnnotationJudged {
    @Deprecated
    public void render(boolean compact) {
        if (compact) {
            step();
        }
    }

    void step() {
    }
}
