// java-kind: library

package com.example;

public class OverrideNotJudged implements Renderer {
    @Override
    public void render(boolean compact) {
        if (compact) {
            step();
        }
    }

    void step() {
    }
}
