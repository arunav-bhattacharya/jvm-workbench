package workbench.generics.l09.demo;

import java.lang.reflect.ParameterizedType;
import java.lang.reflect.Type;
import java.util.List;
import java.util.Map;

/** The Java form of TypeTokenDemo.kt: a super type token, the only way to write down a full type in Java code. */
public class TypeTokenDemoJava {

    static abstract class TypeRef<T> {
        final Type type;

        protected TypeRef() {
            // getClass() is the anonymous subclass. Its declared superclass is TypeRef<the type that you wrote>.
            type = ((ParameterizedType) getClass().getGenericSuperclass()).getActualTypeArguments()[0];
        }
    }

    // In a generic method, the token holds the letter T.
    static <T> Type listToken() { return new TypeRef<List<T>>() {}.type; }

    public static void main(String[] args) {
        // 1. The token holds the full type.
        System.out.println("token:    " + new TypeRef<List<String>>() {}.type);

        // 2. The limit: the letter T, and not String.
        System.out.println("in a generic method: " + TypeTokenDemoJava.<String>listToken());

        // 3. A longer type.
        System.out.println("token:    " + new TypeRef<Map<String, List<Integer>>>() {}.type);

        // Wrong line. Remove the slashes, predict the error, and run.
        // System.out.println(new TypeRef<String>().type);
    }
}
