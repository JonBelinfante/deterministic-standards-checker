// java-kind: test

package com.example;

public class DeclaresDisabledTest {
    @interface Disabled {
        String value() default "ABC-170: declared here";
    }

    @interface Ignore {
    }
}
