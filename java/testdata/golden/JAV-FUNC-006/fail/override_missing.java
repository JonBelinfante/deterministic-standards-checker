// java-kind: library

package com.example;

public class OverrideMissing implements Renderer {
    public void render(boolean compact) {
        if (compact) {
            step();
        }
    }

    void step() {
    }
}
