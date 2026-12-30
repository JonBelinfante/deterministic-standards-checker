// java-kind: library

package com.example;

public class CloseWithArgument {
    public void shut(Gate gate) {
        try {
            gate.close(true);
        } catch (IllegalStateException e) {
        }
    }

    interface Gate {
        void close(boolean force);
    }
}
