import { queryOptions, useMutation, useQueryClient, type QueryClient } from "@tanstack/react-query";
import { useEffect, useRef } from "react";

import { changePassword, getMe, logIn, logOut, setPassword } from "@/features/auth/api";
import type { User } from "@/features/auth/schema";

export const meQuery = queryOptions({
  queryKey: ["auth", "me"],
  queryFn: ({ signal }) => getMe(signal),
  staleTime: 60_000,
  // Someone may have signed out or in from another tab: ask on every return.
  refetchOnWindowFocus: "always",
});

const isPrivate = (query: { queryKey: readonly unknown[] }) => query.queryKey[0] !== "auth";

/** Another tab changed who is signed in: drop what was loaded, and load it again. */
export function useDropDataOfPreviousUser(userId: string | undefined) {
  const queryClient = useQueryClient();
  const previous = useRef<string>(undefined);
  useEffect(() => {
    if (userId === undefined) return;
    if (previous.current !== undefined && previous.current !== userId) {
      void queryClient.resetQueries({ predicate: isPrivate });
    }
    previous.current = userId;
  }, [userId, queryClient]);
}

/** One person's data must never be shown to the next one on the same screen. */
function switchUser(queryClient: QueryClient, user: User | null) {
  queryClient.removeQueries({ predicate: isPrivate });
  queryClient.setQueryData(meQuery.queryKey, user);
}

export function useLogIn() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: logIn,
    onSuccess: (user) => {
      switchUser(queryClient, user);
    },
  });
}

export function useLogOut() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: logOut,
    onSuccess: () => {
      switchUser(queryClient, null);
    },
  });
}

export function useSetPassword() {
  return useMutation({ mutationFn: setPassword });
}

export function useChangePassword() {
  return useMutation({ mutationFn: changePassword });
}
