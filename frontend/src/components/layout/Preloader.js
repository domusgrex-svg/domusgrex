import { useEffect, useState } from "react";
import { AnimatePresence, motion, useReducedMotion } from "framer-motion";

export default function Preloader() {
  const [visible, setVisible] = useState(true);
  const reduceMotion = useReducedMotion();

  useEffect(() => {
    const timer = window.setTimeout(() => setVisible(false), reduceMotion ? 250 : 760);
    return () => window.clearTimeout(timer);
  }, [reduceMotion]);

  return (
    <AnimatePresence>
      {visible && (
        <motion.div
          key="site-preloader"
          className="site-preloader"
          data-testid="site-preloader"
          initial={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          transition={{ duration: reduceMotion ? 0 : 0.28, ease: "easeOut" }}
          aria-hidden="true"
        >
          <div className="site-preloader__content">
            <img src="/assets/domusgrex-logo.png" alt="" width="571" height="68" />
            <span className="site-preloader__track">
              <span className="site-preloader__progress" />
            </span>
          </div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
