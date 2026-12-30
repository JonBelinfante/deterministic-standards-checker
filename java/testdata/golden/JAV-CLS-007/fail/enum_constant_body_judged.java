// java-kind: library

package com.example;

public enum EnumConstantBodyJudged {
    ONE {
        private int unused;

        private int idle() {
            return 0;
        }

        @Override
        int value() {
            return 1;
        }
    };

    abstract int value();
}
